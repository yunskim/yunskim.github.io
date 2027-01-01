# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4==4.14.3", "scikit-learn==1.7.2"]
# ///
"""교재 검색과 근거가 있는 답변. uv run book-rag.py [질문] [--html 파일] [--eval]"""
import argparse
from hashlib import sha256
import re
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer

URL = "https://yunskim.github.io/ko/volumes/linear-analysis.html"
QUESTION = "주성분 예에서 전체 제곱 길이의 몇 퍼센트를 남기나?"
TESTS = [
    (QUESTION, "43D.1", "전체 제곱 길이"),
    ("Ridge 회귀는 무엇에 벌점을 주는가?", "43C.2", "Ridge 회귀"),
    ("평균이 제곱거리 합을 최소로 만드는 이유는?", "43F.1", "교차항"),
    ("비음수 행렬분해의 재료는 무엇인가?", "43H.2", "비음수 행렬분해"),
    ("세종대왕의 생일은 언제인가?", None, ""),
]
MIN_SCORE = .12
NO_ANSWER = "이 범위에서 답을 확인할 근거가 부족합니다."


def paragraphs(html):
    # 공개된 본문만 읽는다. 차례, 그림 설명, 주석은 색인에서 뺀다.
    dom = BeautifulSoup(html, "html.parser")
    for t in dom.select("nav,figure,aside,script,style,.sidenote,.marginnote,label"):
        t.decompose()
    for math in dom.select("math"):
        tex = math.find("annotation")
        math.replace_with(tex.get_text() if tex else math.get_text())
    # 별도 행에 있는 수식도 그 식을 소개하는 문단과 함께 둔다.
    for eq in dom.select(".numbered-equation"):
        intro = eq.find_previous_sibling()
        if intro and intro.name == "p":
            intro.append(" " + eq.find("p").get_text())
            eq.decompose()
    section = None
    for node in dom.select("h1,h2,h3,h4,p"):
        if node.name != "p":
            section = None
            m = re.match(r"(43[C-H]\.[12])\s", node.get_text(strip=True))
            if node.name == "h4" and m:
                section, link, n = m[1], URL + "#" + quote(node["id"]), 0
        elif section and not node.select_one(".display, .equation-number"):
            text = " ".join(node.get_text().split())
            if len(text) >= 30:
                n += 1
                yield section, n, text, link


def make_search(rows):
    if {r[0] for r in rows} != {f"43{letter}.{i}" for letter in "CDEFGH" for i in (1, 2)}:
        raise ValueError("대상 절이 바뀌었습니다. 제3편 원문과 추출 규칙을 확인하세요.")
    vec = TfidfVectorizer(analyzer="char", ngram_range=(2, 4), norm="l2")
    matrix = vec.fit_transform(row[2] for row in rows)

    def search(question):
        scores = (matrix @ vec.transform([question]).T).toarray().ravel()
        return [(float(scores[i]), *rows[i]) for i in (-scores).argsort(kind="stable")[:3]]
    return search


def answer(question, hits):
    # 숫자를 원문에서 추출해 문장을 만드는 좁은 규칙이다. 나머지는 검색 결과만 보인다.
    if question.strip() != QUESTION:
        return NO_ANSWER
    for score, section, n, text, url in hits:
        if score < MIN_SCORE or section != "43D.1":
            continue
        m = re.search(r"전체 제곱 길이 (\d+) 중 (\d+)%를 남긴다", text)
        if m:
            total, percent = map(int, m.groups())
            return (f"네 점의 첫 주성분에 남는 제곱 길이는 {total}의 {percent}%, "
                    f"곧 {total * percent / 100:g}입니다. [{section} · {n}] {url}")
    return NO_ANSWER


def evaluate(search):
    for question, target, keyword in TESTS:
        hits = search(question)
        found = next((rank for rank, (s, sec, _, text, _) in enumerate(hits, 1)
                      if s >= MIN_SCORE and sec == target and keyword in text), None)
        if target is None:
            print(question, "검색 보류", hits[0][0] < MIN_SCORE, "답변 보류", answer(question, hits) == NO_ANSWER)
        else:
            print(question, "근거 순위", found, "최고 점수", round(hits[0][0], 3))


def generate(question, hits, model):
    # 검색한 자료와 질문은 이 컴퓨터에서만 처리한다.
    from llama_cpp import Llama
    evidence = {str(i): row for i, row in enumerate(hits, 1) if row[0] >= MIN_SCORE}
    if not evidence:
        return NO_ANSWER
    if "퍼센트" in question:
        evidence = {i: row for i,row in evidence.items() if "%" in row[3]}
        if not evidence:
            return NO_ANSWER
    context = "\n".join(f"[{i}] {row[3]}" for i, row in evidence.items())
    llm = Llama(model_path=str(model), n_ctx=4096, n_gpu_layers=0, seed=42, verbose=False)
    messages = [
        {"role": "system", "content": "자료의 한 문장을 바탕으로 짧게 답하라. 숫자와 단위는 그대로 써라. "
         "답 끝에 자료 번호를 [1]처럼 하나만 붙여라. 근거가 부족하면 모름이라고 답하라."},
        {"role": "user", "content": f"자료\n{context}\n질문\n{question}"},
    ]
    result = llm.create_chat_completion(messages=messages, temperature=0, max_tokens=120)
    draft = result["choices"][0]["message"]["content"].strip()
    refs = re.findall(r"\[(\d+)\]", draft)
    if not refs and len(evidence) == 1 and draft:
        # 문단 하나만 넘겼다면 출처 번호는 프로그램이 붙인다.
        refs = list(evidence)
        draft += f" [{refs[0]}]"
    if len(refs) != 1 or refs[0] not in evidence or "모름" in draft:
        return NO_ANSWER
    _, section, n, text, url = evidence[refs[0]]
    percentages = set(re.findall(r"\d+(?:\.\d+)?%", draft))
    if "퍼센트" in question and not percentages:
        return NO_ANSWER
    if not percentages.issubset(re.findall(r"\d+(?:\.\d+)?%", text)):
        return NO_ANSWER
    return f"검토할 초안 {draft}\n[{refs[0]}] {section} · {n} {url}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default=QUESTION)
    parser.add_argument("--html", type=Path, help="저장해 둔 제3편 HTML로 실습")
    parser.add_argument("--eval", action="store_true")
    parser.add_argument("--model", type=Path, help="선택 사항. 로컬 대화 모델 GGUF 파일")
    args = parser.parse_args()
    if args.html:
        html = args.html.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            html = response.read()
    rows = list(paragraphs(html.decode("utf-8")))
    print("문단 수", len(rows), "색인 원문", sha256(repr(rows).encode()).hexdigest()[:12])
    search = make_search(rows)
    if args.eval:
        evaluate(search)
    hits = search(args.question)
    for score, section, n, text, url in hits:
        print(f"{score:.3f} [{section} · {n}]", text, url)
    if args.question.strip() == QUESTION or hits[0][0] < MIN_SCORE:
        print(answer(args.question, hits))
    elif not args.model:
        print("자유 질문은 검색 결과만 표시합니다. 답변 초안에는 --model이 필요합니다.")
    if args.model:
        print(generate(args.question, hits, args.model))


if __name__ == "__main__":
    main()
