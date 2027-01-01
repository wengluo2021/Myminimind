"""Record retrieval and paired MiniMind answers for the frozen interview evaluation."""

import argparse
import hashlib
import json
import os
import platform
import time
from pathlib import Path
from types import SimpleNamespace

from tools.search_knowledge import DEFAULT_KNOWLEDGE, search


ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / 'data/interview/eval/questions.jsonl'
CHECKPOINT = ROOT / 'out/full_sft_768.pth'
MAX_INPUT = 512
MAX_NEW = 128
TOP_K = 3
RAG_INSTRUCTION = ('请用中文简短回答。只根据参考资料作答，不要编造。'
                   '资料不够时说明缺少什么；用到资料时标出对应编号。')
SHORT_INSTRUCTION = '仅据资料用中文简答，勿编造；引用标编号，缺资料就说缺什么。'
EVIDENCE_GAPS = {
    'eval_dsa_004': '缺少同等条件下改动前后的生产内存和 p99 延迟测量。',
    'eval_sql_004': '缺少存储过程定义及异常处理、数据库版本和客户端事务边界。',
    'eval_net_004': '缺少那次故障的网关与上游日志、请求追踪和事故记录。',
    'eval_eng_004': '缺少目标环境的实测延迟、服务目标和上下游超时约束。',
    'eval_dsa_003': '当前只找到右边界的定义和计数关系，未召回左边界查找条件。',
    'eval_py_002': '卡片说明了连续分隔符的空字段，但未明确末尾分隔符会留下空字段。',
    'eval_net_002': '卡片证明片段不发送，但未明确查询参数可随 HTTP 请求目标发送。',
}


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def rag_prompt(question, cards, instruction):
    context = [f"[{card['id']}] {card['title']}：{card['text']}" for card in cards]
    return f"{instruction}\n\n参考资料：\n" + '\n'.join(context) + f'\n\n问题：{question}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='New JSONL file for the raw results')
    parser.add_argument('--device', default='cuda:0')
    parser.add_argument('--ablation-from', type=Path, help='Use a prior raw run for the evidence and prompt comparison')
    args = parser.parse_args()
    args.output = args.output.resolve()

    questions = read_jsonl(QUESTIONS)
    approved_ids = sorted(card['id'] for card in read_jsonl(DEFAULT_KNOWLEDGE)
                          if card['review_status'] == 'approved')
    expected_ids = {card_id for question in questions for card_id in question['expected_source_ids']}
    if len(questions) != 20 or len(approved_ids) != 24 or set(approved_ids) != expected_ids:
        parser.error('This run requires the frozen 20 questions and their exact 24 approved cards')

    rows = []
    for question in questions:
        hits = search(DEFAULT_KNOWLEDGE, question['question'], TOP_K)
        ids = [card['id'] for card in hits]
        expected = question['expected_source_ids']
        rows.append({
            **question,
            'retrieved': [{key: card[key] for key in ('id', 'title', 'text', 'source_url')} for card in hits],
            'missed_expected_ids': [card_id for card_id in expected if card_id not in ids],
            'unlabeled_hit_ids': [card_id for card_id in ids if card_id not in expected],
        })

    import torch
    import transformers
    from eval_llm import init_model

    os.chdir(ROOT)
    model, tokenizer = init_model(SimpleNamespace(
        load_from=str(ROOT / 'model'), hidden_size=768, num_hidden_layers=8,
        use_moe=0, inference_rope_scaling=False, save_dir='out', weight='full_sft',
        device=args.device, lora_weight='None',
    ))

    def encode(text):
        prompt = tokenizer.apply_chat_template(
            [{'role': 'user', 'content': text}], tokenize=False,
            add_generation_prompt=True, open_thinking=False,
        )
        return tokenizer(prompt, return_tensors='pt', add_special_tokens=False)

    def answer(text, inputs):
        inputs = inputs.to(args.device)
        size = inputs['input_ids'].shape[1]
        start = time.perf_counter()
        with torch.inference_mode():
            output = model.generate(
                inputs=inputs['input_ids'], attention_mask=inputs['attention_mask'],
                max_new_tokens=MAX_NEW, do_sample=False, top_p=1.0, temperature=1.0,
                pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id,
            )[0, size:].tolist()
        return {
            'prompt': text, 'input_tokens': size, 'generated_tokens': len(output),
            'hit_output_limit': len(output) == MAX_NEW and output[-1] != tokenizer.eos_token_id,
            'elapsed_seconds': round(time.perf_counter() - start, 3),
            'answer': tokenizer.decode(output, skip_special_tokens=True),
        }

    metadata = {
        'kind': 'run_metadata', 'evaluation_sha256': sha256(QUESTIONS),
        'knowledge_sha256': sha256(DEFAULT_KNOWLEDGE), 'checkpoint_sha256': sha256(CHECKPOINT),
        'tokenizer_sha256': {name: sha256(ROOT / 'model' / name)
                             for name in ('tokenizer.json', 'tokenizer_config.json')},
        'approved_card_ids': approved_ids, 'retrieval_top_k': TOP_K,
        'device': args.device, 'device_name': (torch.cuda.get_device_name(args.device)
                                             if args.device.startswith('cuda') else platform.processor()),
        'python': platform.python_version(), 'torch': torch.__version__,
        'transformers': transformers.__version__, 'decoding': 'greedy',
        'max_input_tokens': MAX_INPUT, 'max_new_tokens': MAX_NEW,
    }
    if args.ablation_from:
        baseline, *baseline_rows = read_jsonl(args.ablation_from)
        comparables = ('evaluation_sha256', 'knowledge_sha256', 'checkpoint_sha256', 'tokenizer_sha256',
                       'approved_card_ids', 'retrieval_top_k', 'device', 'device_name', 'torch',
                       'transformers', 'decoding', 'max_input_tokens', 'max_new_tokens')
        if any(metadata[key] != baseline[key] for key in comparables):
            parser.error('Baseline data, runtime or model settings differ')
        if [(row['id'], row['retrieved']) for row in rows] != [
            (row['id'], row['retrieved']) for row in baseline_rows
        ]:
            parser.error('Baseline retrieval differs')
        if any(row['rag']['prompt'] != rag_prompt(row['question'], row['retrieved'], RAG_INSTRUCTION)
               for row in baseline_rows):
            parser.error('Baseline prompt differs')
        metadata['baseline_sha256'] = sha256(args.ablation_from)
        metadata['evidence_policy'] = 'offline expected-source filter plus documented card-content gaps'

    with args.output.open('x', encoding='utf-8', newline='\n') as destination:
        print(json.dumps(metadata, ensure_ascii=False), file=destination, flush=True)
        for row in rows:
            question = row['question']
            if args.ablation_from:
                filtered = [card for card in row['retrieved'] if card['id'] in row['expected_source_ids']]
                gap = EVIDENCE_GAPS.get(row['id'])
                if gap is None and (row['missed_expected_ids'] or not row['expected_source_ids']):
                    raise ValueError(f"{row['id']} needs a documented evidence gap")
                row['evidence_only'] = {'status': 'insufficient' if gap else 'sufficient',
                                        'missing_evidence': gap, 'cards': filtered}
                row['filtered_card_ids'] = [card['id'] for card in filtered]
                prompts = {
                    'filtered': rag_prompt(question, filtered, RAG_INSTRUCTION),
                    'short_prompt': rag_prompt(question, row['retrieved'], SHORT_INSTRUCTION),
                }
            else:
                row['provided_card_ids'] = [card['id'] for card in row['retrieved']]
                prompts = {
                    'direct': f'请用中文简短回答。不能确定时说明缺少的信息。\n\n问题：{question}',
                    'rag': rag_prompt(question, row['retrieved'], RAG_INSTRUCTION),
                }
            for name, prompt in prompts.items():
                inputs = encode(prompt)
                if inputs['input_ids'].shape[1] > MAX_INPUT:
                    raise ValueError(f"{row['id']} exceeded the {MAX_INPUT}-token input limit")
                row[name] = answer(prompt, inputs)
            print(json.dumps(row, ensure_ascii=False), file=destination, flush=True)
            print(row['id'], flush=True)


if __name__ == '__main__':
    main()
