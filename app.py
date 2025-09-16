import os
from flask import Flask, render_template, request, redirect
from datetime import datetime
import csv

app = Flask(__name__)
app.jinja_env.charset = 'utf-8'

CSV_FILE = 'mood_log.csv'

# 初回起動時にCSVがなければヘッダー作成
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["date", "mood", "weather"])

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        mood = request.form['mood']
        weather = request.form['weather']
        date = datetime.now().strftime('%Y-%m-%d')
        print(">>> 保存予定:", date, mood, weather)  # デバッグ用
        with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([date, mood, weather])
        print(">>> CSVに書き込み完了")  # デバッグ
        return redirect('/')

    #CSV読み込み
    records = []
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)#ヘッダーを飛ばす
        for idx, row in enumerate(reader):
            if len(row) == 3:
                records.append({
                    "id":idx,
                    "date": row[0],
                    "mood": row[1],
                    "weather": row[2]
                })
    # 最新順表示（IDはCSVの行番号のまま）
    records_display = list(reversed(records))
    return render_template('index.html', records=records_display)

@app.route('/delete/<int:record_display_id>')
def delete(record_display_id):
    # CSV全行読み込み
    records = []
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        headers = next(reader) #ヘッダーを保存
        for row in reader:
            if len(row) == 3:
                records.append(row)

    # 表示用ID → CSV行番号に変換
    csv_id = len(records) - 1 - record_display_id
    if 0 <= csv_id < len(records):
        del records[csv_id]

    # CSVに書き戻す
    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(records)

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
