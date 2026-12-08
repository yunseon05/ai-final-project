# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    최댓값 = 설정["최댓값"]
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            원값 = 원값.strip()

            if 설정["이름"] == "운동기록" and 원값.endswith("시간"):
                값 = round(float(원값[:-2]) * 60)
            elif 설정["이름"] == "운동기록" and 원값.endswith("분"):
                값 = int(원값[:-1])
            else:
                값 = int(원값)

        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 최댓값:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번에 구한다."""
    결과 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]

        결과[분류][0] = 결과[분류][0] + 값
        결과[분류][1] = 결과[분류][1] + 1

        if 값 > 결과[분류][2]:
            결과[분류][2] = 값

    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 결과를 큰 값부터 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (
            분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계, 건수, 최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")




def 내보내기(남김, 경로="운동기록_분석결과.csv"):
    """종목별 분석 결과를 CSV 파일로 저장한다."""
    묶음 = 묶기(남김)

    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["종목", "합계(분)", "건수", "최댓값(분)"])

        for 종목 in sorted(묶음, key=lambda k: -묶음[k][0]):
            합계, 건수, 최대 = 묶음[종목]
            쓰기.writerow([종목, 합계, 건수, 최대])

    print("CSV 파일 저장 완료:", 경로)

def 찾기(남김):
    """사용자가 검색한 운동 종목의 분석 결과를 출력한다."""
    묶음 = 묶기(남김)

    print()
    print("[운동 종목 검색]")
    종목 = input("검색할 운동 종목: ").strip()

    if 종목 not in 묶음:
        print("해당 운동 종목의 기록이 없습니다.")
        return

    합계, 건수, 최대 = 묶음[종목]
    평균 = 합계 / 건수

    print("운동 종목: %s" % 종목)
    print("합계: %s 분" % format(합계, ","))
    print("건수: %d 건" % 건수)
    print("최댓값: %d 분" % 최대)
    print("평균: %.1f 분" % 평균)


def main():
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]
    else:
        이름 = config.사용할_도메인

    설정 = config.DOMAINS[이름]
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    내보내기(남김)
    찾기(남김)

if __name__ == "__main__":
    main()
