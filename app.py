from flask import Flask, render_template_string, request, jsonify
from query_portfolio import get_all_funds, get_overlap_between_funds

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Fund Overlap Analyzer</title>
    <style>
        body { font-family: Arial; margin: 40px; }
        select { padding: 8px; margin: 10px; width: 300px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
        button:hover { background: #0056b3; }
        table { border-collapse: collapse; width: 100%; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background: #f2f2f2; }
        #result { margin-top: 20px; }
    </style>
</head>
<body>
    <h1>Mutual Fund Overlap Analyzer</h1>
    <div>
        <select id="fund1">
            <option value="">Select Fund 1</option>
            {% for fund in funds %}
            <option value="{{ fund }}">{{ fund }}</option>
            {% endfor %}
        </select>
        <select id="fund2">
            <option value="">Select Fund 2</option>
            {% for fund in funds %}
            <option value="{{ fund }}">{{ fund }}</option>
            {% endfor %}
        </select>
        <button onclick="compare()">Compare</button>
    </div>
    <div id="result"></div>
    <script>
        async function compare() {
            const fund1 = document.getElementById('fund1').value;
            const fund2 = document.getElementById('fund2').value;
            if (!fund1 || !fund2) { alert('Select both funds'); return; }
            const res = await fetch('/compare', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({fund1, fund2})
            });
            const data = await res.json();
            let html = `<h3>Overlap: ${data.count} instruments</h3><table><tr><th>Instrument</th><th>Industry</th><th>${fund1} %</th><th>${fund2} %</th></tr>`;
            data.data.forEach(row => {
                html += `<tr><td>${row.instrument_name}</td><td>${row.industry}</td><td>${row.pct_fund1}</td><td>${row.pct_fund2}</td></tr>`;
            });
            html += '</table>';
            document.getElementById('result').innerHTML = html;
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML, funds=get_all_funds())

@app.route('/compare', methods=['POST'])
def compare():
    data = request.json
    overlap = get_overlap_between_funds(data['fund1'], data['fund2'])
    return jsonify({'count': len(overlap), 'data': overlap.to_dict('records')})

if __name__ == '__main__':
    app.run(debug=True)
