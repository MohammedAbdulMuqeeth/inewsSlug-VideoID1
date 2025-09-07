# app.py
from flask import Flask, render_template, request
from inews_client import get_stories

app = Flask(__name__)

@app.route('/', methods=['GET','POST'])
def index():
    stories = []
    error   = None
    queue   = ""
    if request.method == 'POST':
        queue = request.form['queue'].strip()
        if queue:
            try:
                stories = get_stories(queue)
            except Exception as e:
                error = str(e)
    return render_template(
        'index.html',
        stories=stories,
        error=error,
        queue=queue
    )

if __name__ == '__main__':
    app.run(debug=True)
