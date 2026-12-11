"""ตรรกะหลักสำหรับตรวจสอบผลการเรียน (ผ่าน / ไม่ผ่าน)"""

import csv
import io
from dataclasses import dataclass

PASS_SCORE = 50.0  # เกณฑ์ผ่านเริ่มต้น (คะแนนเต็ม 100)

# (คะแนนขั้นต่ำ, เกรด, แต้มเกรด)
GRADE_TABLE = [
    (80, "A", 4.0),
    (75, "B+", 3.5),
    (70, "B", 3.0),
    (65, "C+", 2.5),
    (60, "C", 2.0),
    (55, "D+", 1.5),
    (50, "D", 1.0),
    (0, "F", 0.0),
]


@dataclass
class Result:
    name: str
    score: float
    grade: str
    point: float
    passed: bool

    @property
    def status(self) -> str:
        return "ผ่าน" if self.passed else "ไม่ผ่าน"


def validate_score(value) -> float:
    try:
        score = float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"คะแนน '{value}' ไม่ใช่ตัวเลข")
    if score != score or not 0 <= score <= 100:  # score != score คือ NaN
        raise ValueError(f"คะแนน {value} ต้องอยู่ระหว่าง 0 ถึง 100")
    return score


def get_grade(score: float):
    for minimum, grade, point in GRADE_TABLE:
        if score >= minimum:
            return grade, point
    return "F", 0.0


def check_result(name: str, score, pass_score: float = PASS_SCORE) -> Result:
    score = validate_score(score)
    grade, point = get_grade(score)
    return Result(name.strip() or "ไม่ระบุชื่อ", score, grade, point, score >= pass_score)


def parse_text(text: str, pass_score: float = PASS_SCORE):
    """อ่านข้อความรูปแบบ 'ชื่อ,คะแนน' ทีละบรรทัด (หรือคั่นด้วยแท็บ)
    คืนค่า (ผลลัพธ์, ข้อผิดพลาด)"""
    results, errors = [], []
    lines = [ln for ln in text.splitlines() if ln.strip()]
    delimiter = "\t" if lines and "\t" in lines[0] else ","
    for line_no, row in enumerate(csv.reader(lines, delimiter=delimiter), start=1):
        if len(row) < 2:
            errors.append(f"บรรทัด {line_no}: ต้องมี 'ชื่อ,คะแนน'")
            continue
        name, score = row[0], row[1]
        if line_no == 1 and score.strip().lower() == "score":
            continue  # ข้ามหัวตาราง
        try:
            results.append(check_result(name, score, pass_score))
        except ValueError as e:
            errors.append(f"บรรทัด {line_no}: {e}")
    return results, errors


def results_to_csv(results) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["name", "score", "grade", "point", "status"])
    for r in results:
        writer.writerow([r.name, r.score, r.grade, r.point, r.status])
    return buf.getvalue()


def summarize(results) -> dict:
    total = len(results)
    passed = sum(r.passed for r in results)
    return {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "average": sum(r.score for r in results) / total if total else 0.0,
        "pass_rate": passed / total * 100 if total else 0.0,
    }
