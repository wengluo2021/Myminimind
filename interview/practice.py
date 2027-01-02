"""Conservative feedback for the three rubric points of py_001."""

import json
import re
import unicodedata
from pathlib import Path


QUESTIONS = Path(__file__).resolve().parents[1] / 'data/interview/processed/questions.jsonl'
PRACTICE_ID = 'py_001'

CLAUSE = re.compile(r'[。；;！!?？\n]+|[,，](?!\s*[)\]])')
LIST = r'(?:列表|(?<![a-z0-9_])list(?![a-z0-9_]))'
TUPLE = r'(?:元组|(?<![a-z0-9_])tuple(?![a-z0-9_]))'
BOTH = rf'(?:{LIST}\s*(?:和|与|及|、|/|跟)\s*{TUPLE}|{TUPLE}\s*(?:和|与|及|、|/|跟)\s*{LIST}|两者|二者)'
NESTED = rf'(?:{TUPLE}(?:里面|之中|中|内|里)(?:的|放了(?:一个)?)?\s*(?:可变的)?{LIST}|(?:内层|里面的|内部的|其中的){LIST})'
CAN = r'(?:可以|能够|能|允许)'
CANNOT = r'(?:不能|不可(?:以)?|不允许|无法)'
CHANGE = r'(?:增删改|原地修改|修改|更改|更换|替换|换掉|插入|删除|增删|添加|改动|改|变)'
TUPLE_TARGET = r'(?:创建后|自身|本身)?(?:的)?(?:元素(?:引用)?|引用|内容|里面的元素|其中的元素)?'


def load_question():
    with QUESTIONS.open(encoding='utf-8') as source:
        for question in map(json.loads, source):
            if question['id'] == PRACTICE_ID and question.get('review_status') == 'approved':
                return question
    return None


def match(clauses, pattern):
    return any(re.search(pattern, clause) for clause in clauses)


def grade_answer(answer, rubric):
    text = unicodedata.normalize('NFKC', answer).casefold().replace('`', '')
    clauses = [part.strip() for part in CLAUSE.split(text) if part.strip()]
    nested_clauses = [part for part in clauses if re.search(NESTED, part)]
    outer_clauses = [part for part in clauses if not re.search(NESTED, part)]

    ordered = match(clauses, rf'{BOTH}\s*(?:都|均)?(?:是|属于)?有序(?:的)?(?:序列|容器)')
    indexed = match(clauses, r'(?:都|均|两者|二者)?\s*(?:可以|能|支持|可)?(?:按|通过|用)?(?:索引|下标)')
    wrong_sequence = match(clauses, rf'无序|(?:不是|并非)有序|(?:不支持|{CANNOT})\s*(?:按)?(?:索引|下标)')

    mutable_list = match(outer_clauses, rf'{LIST}\s*(?:本身)?\s*(?:{CAN}\s*{CHANGE}|(?:是)?可变)')
    immutable_tuple = match(outer_clauses, rf'{TUPLE}\s*{TUPLE_TARGET}\s*(?:{CANNOT}\s*{CHANGE}|(?:是)?不可变)')
    wrong_mutability = match(outer_clauses, rf'{LIST}\s*(?:{CANNOT}\s*{CHANGE}|(?:是)?不可变)') or match(
        outer_clauses, rf'{TUPLE}\s*{TUPLE_TARGET}\s*(?:{CAN}\s*{CHANGE}|(?:是)?可变)')

    mutable_nested = match(nested_clauses, rf'{NESTED}\s*(?:本身|自身)?\s*(?:仍然?|还|也)?\s*{CAN}\s*{CHANGE}') or match(
        clauses, rf'(?<!不){CAN}\s*{CHANGE}\s*{NESTED}')
    wrong_nested = match(nested_clauses, rf'{NESTED}\s*(?:本身|自身)?\s*(?:也|都)?\s*(?:{CANNOT}\s*{CHANGE}|(?:是)?不可变)') or match(
        clauses, rf'{CANNOT}\s*{CHANGE}\s*{NESTED}')
    wrong_nested |= bool(re.search(r'\b\w+\s*\[\s*0\s*\]\s*=(?!=)', text))
    # Check a concrete tuple-with-list example without executing submitted code.
    assignment = re.search(r'\b([a-z_]\w*)\s*=\s*\(\s*\[[\d,\s]*\]\s*,\s*\)', text)
    example = bool(assignment and re.search(
        rf'\b{re.escape(assignment[1])}\s*\[\s*0\s*\]\s*\.append\(\s*\d+\s*\)',
        text[assignment.end():],
    ))

    checks = {
        'sequence': (ordered and indexed, wrong_sequence,
                     '需要同时说明两者有序、可以按索引访问。'),
        'mutability': (mutable_list and immutable_tuple, wrong_mutability,
                       '对比列表可以增删改与元组不能替换元素引用。'),
        'nested_list': (mutable_nested and example, wrong_nested,
                        '需要说清元组内列表可原地修改，并给出例子，例如先定义 t = ([1],)，再调用 t[0].append(2)。'),
    }
    uncertain = bool(re.search(r'不确定|可能|似乎|也许|不一定|不知道|我猜', text))
    results = []
    for point in rubric:
        covered, conflicting, hint = checks[point['id']]
        if conflicting or (covered and uncertain):
            status = 'needs_review'
            hint = '回答中有相反或不确定的说法。' + hint
        elif covered:
            status = 'covered'
            hint = '回答包含这个评分点。'
        else:
            status = 'missing'
        results.append({**point, 'status': status, 'feedback': hint})
    return results
