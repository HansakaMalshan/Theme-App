import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "super_secret_key_for_session" # Security එක සඳහා

# Upload කරන වීඩියෝ සේව් වන Folder එක සකස් කිරීම
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Temporary Database (ඇප් එක Restart කරන විට දත්ත මැකී යයි. පසුව SQLite එකක් දාන්න පුළුවන්)
USERS = {} 
VIDEOS = [] # { 'title': '...', 'filename': '...' }

@app.route('/')
def index():
    # User Login වී නැත්නම් Login Page එකට යැවීම
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', videos=VIDEOS, username=session['username'])


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in USERS:
            flash("Username එක දැනටමත් භාවිතයේ පවතී!", "danger")
        else:
            USERS[username] = password
            flash("ලියාපදිංචිය සාර්ථකයි! දැන් Login වන්න.", "success")
            return redirect(url_for('login'))
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in USERS and USERS[username] == password:
            session['username'] = username
            return redirect(url_for('index'))
        else:
            flash("Username හෝ Password වැරදියි!", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'username' not in session:
        return redirect(url_for('login'))
        
    title = request.form.get('title')
    video_file = request.files.get('video')
    
    if video_file and title:
        filename = secure_filename(video_file.filename)
        video_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        # වීඩියෝ ලැයිස්තුවට එකතු කිරීම
        VIDEOS.append({'title': title, 'filename': filename})
        flash("වීඩියෝව සාර්ථකව Upload වුණා!", "success")
        
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
