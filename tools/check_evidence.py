"""Conservative evidence display for a small set of supported query patterns."""

import argparse
import json
import re
import unicodedata
from pathlib import Path

from tools.search_knowledge import DEFAULT_KNOWLEDGE, search


# Full matches keep the gate from treating a supported term inside an unrelated
# or compound request as sufficient evidence. Rules identify scope, not answers.
RULES = (
    (r"(?:python\s*)?(?:str\.)?split(?:\(\s*['\"],['\"]\s*\))?\s*"
     r'(?:用逗号切分时|按逗号切分时|显式指定逗号时)?(?:会不会保留|是否保留|会保留)?'
     r'(?:字符串)?(?:末尾|结尾)(?:逗号)?(?:的|产生的|后的)?(?:空字段|空字符串|空值)[吗么呢]?',
     ('kb_py_str_split',), '需要显式分隔符与末尾空字段的 Python 规则。'),
    (r'(?:http\s*)?(?:请求目标|请求|url)(?:里的|中的)?(?:查询参数|查询字符串)(?:和|与)'
     r'(?:片段|锚点)(?:都会|分别会|会)(?:发送|发给|传给)(?:到)?服务器[吗么呢]?',
     ('kb_net_url_fragment',), '需要 HTTP 请求目标对查询参数和片段的规定。'),
    (r'(?:有序数组|有序列表|二分查找)?\s*(?:如何|怎么)?\s*(?:用)?\s*'
     r'(?:左边界.{0,8}右边界|bisect_left.{0,12}bisect_right).{0,16}(?:计数|次数|重复值)[吗么呢]?',
     ('kb_dsa_bisect_left', 'kb_dsa_bisect_right'), '需要二分左边界、右边界和计数关系的定义。'),
    (r'(?:python\s*)?(?:queue\.join(?:\(\))?)\s*(?:是在等|等的是|是等|等到)'
     r'(?:队列空了?还是)?(?:任务完成|任务处理完|处理完)[吗么呢]?',
     ('kb_eng_queue_join',), '需要队列变空和任务处理完成之间的区别。'),
)
EXTRA_REQUEST = re.compile(r'[。！？?!；;]|另外|顺便|以及|并且|答完|再说|同时给|另外再')
CONTEXT_GAPS = (
    (r'线上|生产|昨[天晚]|事故|故障|p99|实测|跑了多久|多少毫秒', '缺少现场日志、链路追踪、运行配置或同条件的实测数据。'),
    (r'内部|本项目|我们|本公司|仓库|目标服务器|部署|配置', '缺少具体项目的代码、配置或运行记录。'),
    (r'哪些版本|哪个版本|多少版本|版本|最早|兼容', '缺少目标版本和对应版本的兼容性资料。'),
)


def evidence_for(path, query):
    text = unicodedata.normalize('NFKC', query).casefold().strip().rstrip('。？！?!').strip()
    for pattern, gap in CONTEXT_GAPS:
        if re.search(pattern, text):
            return {'status': 'insufficient', 'missing_evidence': gap, 'cards': []}

    if not EXTRA_REQUEST.search(text):
        for pattern, required, gap in RULES:
            if re.fullmatch(pattern, text):
                hits = search(path, query, 3)
                cards = [card for card in hits if card['id'] in required]
                if len(cards) == len(required):
                    return {'status': 'sufficient', 'missing_evidence': None, 'cards': cards}
                return {'status': 'insufficient', 'missing_evidence': gap, 'cards': cards}

    return {
        'status': 'insufficient',
        'missing_evidence': '未确认现有资料覆盖整个问题；请缩小到单一知识点，或提供相应文档、代码或样例。',
        'cards': [],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query')
    parser.add_argument('--input', type=Path, default=DEFAULT_KNOWLEDGE)
    args = parser.parse_args()
    if not args.query.strip():
        parser.error('query must not be empty')
    print(json.dumps(evidence_for(args.input, args.query), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
