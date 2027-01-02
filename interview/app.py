import re
import secrets
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from interview.practice import grade_answer, load_question
from interview.practice_store import practice_history, save_submission
from tools.check_evidence import evidence_for
from tools.search_knowledge import DEFAULT_KNOWLEDGE


app = FastAPI(title='MiniMind 面试自习室')
PRACTICE_COOKIE = 'minimind_practice'


def practice_owner(request):
    token = request.cookies.get(PRACTICE_COOKIE, '')
    return token if re.fullmatch(r'[A-Za-z0-9_-]{43}', token) else None


def set_practice_cookie(request, response, owner):
    response.set_cookie(PRACTICE_COOKIE, owner, max_age=365 * 24 * 60 * 60,
                        httponly=True, samesite='strict', secure=request.url.scheme == 'https')


class EvidenceQuery(BaseModel):
    query: str = Field(min_length=1, max_length=500)


class PracticeSubmission(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)


@app.get('/', include_in_schema=False)
def home(request: Request):
    response = FileResponse(Path(__file__).with_name('index.html'), headers={'Cache-Control': 'no-store'})
    if practice_owner(request) is None:
        set_practice_cookie(request, response, secrets.token_urlsafe(32))
    return response


@app.post('/api/evidence')
def check_evidence(request: EvidenceQuery):
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=422, detail='请输入问题。')
    return evidence_for(DEFAULT_KNOWLEDGE, query)


def practice_question():
    question = load_question()
    if question is None:
        raise HTTPException(status_code=404, detail='练习题暂不可用。')
    return question


@app.get('/api/practice/question')
def get_practice_question():
    question = practice_question()
    return {key: question[key] for key in ('id', 'topic', 'difficulty', 'question')}


@app.post('/api/practice/submit')
def submit_practice(submission: PracticeSubmission, request: Request, response: Response):
    answer = submission.answer.strip()
    if not answer:
        raise HTTPException(status_code=422, detail='请先填写答案。')
    question = practice_question()
    feedback = grade_answer(answer, question['rubric'])
    owner = practice_owner(request)
    submission_owner = owner or secrets.token_urlsafe(32)
    try:
        save_submission(submission_owner, question['id'], question['question'], submission.answer, feedback)
    except (OSError, sqlite3.Error) as error:
        raise HTTPException(status_code=503, detail='暂时无法保存练习记录，请重试。') from error
    if owner is None:
        set_practice_cookie(request, response, submission_owner)
    response.headers['Cache-Control'] = 'no-store'
    return {'id': question['id'], 'feedback': feedback,
            'reference_answer': question['reference_answer']}


@app.get('/api/practice/history')
def get_practice_history(request: Request, response: Response):
    response.headers['Cache-Control'] = 'no-store'
    try:
        return practice_history(practice_owner(request))
    except sqlite3.Error as error:
        raise HTTPException(status_code=503, detail='暂时无法读取练习记录。') from error


@app.get('/api/practice/history/{submission_id}')
def get_practice_record(submission_id: int, request: Request, response: Response):
    response.headers['Cache-Control'] = 'no-store'
    if not 0 < submission_id <= 2**63 - 1:
        raise HTTPException(status_code=404, detail='未找到这条练习记录。')
    try:
        records = practice_history(practice_owner(request), submission_id)
    except (sqlite3.Error, ValueError) as error:
        raise HTTPException(status_code=503, detail='暂时无法读取练习记录。') from error
    if not records:
        raise HTTPException(status_code=404, detail='未找到这条练习记录。')
    return records[0]
