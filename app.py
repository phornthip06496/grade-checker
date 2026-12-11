"""เว็บไซต์ตรวจสอบผลการเรียน (ผ่าน / ไม่ผ่าน) ด้วย Flask

รัน:  python app.py   แล้วเปิด http://127.0.0.1:5000
"""

from flask import Flask, Response, render_template, request

from grader import PASS_SCORE, parse_text, results_to_csv, summarize

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024  # จำกัดขนาดอัปโหลด 1 MB

SAMPLE = "สมชาย ใจดี,85\nสมหญิง รักเรียน,72.5\nมานะ อดทน,49\nวิชัย เก่งกล้า,50\nปราณี มีสุข,38"


def read_input():
    """อ่านข้อมูลจากฟอร์ม (ไฟล์ CSV ที่อัปโหลดมีลำดับก่อนข้อความ)"""
    text = request.form.get("data", "")
    upload = request.files.get("file")
    if upload and upload.filename:
        try:
            text = upload.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            return text, PASS_SCORE, ["ไฟล์ต้องเป็น CSV แบบเข้ารหัส UTF-8"]
    try:
        pass_score = float(request.form.get("pass_score", PASS_SCORE))
        if not 0 <= pass_score <= 100:
            raise ValueError
    except ValueError:
        return text, PASS_SCORE, ["เกณฑ์ผ่านต้องเป็นตัวเลข 0-100 (ใช้ค่าเริ่มต้น 50 แทน)"]
    return text, pass_score, []


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", data="", pass_score=PASS_SCORE,
                               results=None, errors=[], sample=SAMPLE)

    text, pass_score, errors = read_input()
    results, parse_errors = parse_text(text, pass_score)
    errors += parse_errors
    if not results and not errors:
        errors.append("กรุณากรอกข้อมูลหรืออัปโหลดไฟล์")
    return render_template(
        "index.html", data=text, pass_score=pass_score, results=results,
        summary=summarize(results) if results else None,
        errors=errors, sample=SAMPLE,
    )


@app.post("/download")
def download():
    text, pass_score, _ = read_input()
    results, _ = parse_text(text, pass_score)
    return Response(
        "\ufeff" + results_to_csv(results),  # BOM ให้ Excel อ่านภาษาไทยถูก
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=grade_results.csv"},
    )


if __name__ == "__main__":
    app.run(debug=False)
