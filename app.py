import os
import base64
from flask import Flask, request, render_template_string
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = Flask(__name__)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

FORM_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>AI Resume Creator</title>
<style>
body { font-family: Arial; background:#f4f6f8; padding:30px; }
.container { background:white; max-width:900px; margin:auto; padding:25px; border-radius:12px; }
input, textarea, select { width:100%; padding:10px; margin:8px 0; }
button { background:#111; color:white; padding:12px 25px; border:none; cursor:pointer; margin-top:10px; }
.exp-box { border:1px solid #ddd; padding:15px; margin:12px 0; border-radius:8px; }
</style>

<script>
function addExperience() {
    let box = document.getElementById("experience-area");
    let div = document.createElement("div");
    div.className = "exp-box";
    div.innerHTML = `
        <input name="company[]" placeholder="Company Name" required>
        <input name="job_title[]" placeholder="Job Title" required>
        <input name="duration[]" placeholder="Duration e.g. Jan 2022 - Present" required>
        <textarea name="responsibility[]" placeholder="Responsibilities / Achievements" required></textarea>
    `;
    box.appendChild(div);
}
</script>
</head>
<body>

<div class="container">
<h2>AI Resume Creator</h2>

<form method="POST" enctype="multipart/form-data">
    <input name="name" placeholder="Full Name" required>
    <input name="email" placeholder="Email" required>
    <input name="phone" placeholder="Phone Number" required>
    <input name="role" placeholder="Target Role e.g. Python Developer" required>

    <textarea name="skills" placeholder="Skills" required></textarea>

    <h3>Experience</h3>
    <div id="experience-area">
        <div class="exp-box">
            <input name="company[]" placeholder="Company Name" required>
            <input name="job_title[]" placeholder="Job Title" required>
            <input name="duration[]" placeholder="Duration e.g. Jan 2022 - Present" required>
            <textarea name="responsibility[]" placeholder="Responsibilities / Achievements" required></textarea>
        </div>
    </div>

    <button type="button" onclick="addExperience()">+ Add Experience</button>

    <textarea name="education" placeholder="Education" required></textarea>
    <textarea name="projects" placeholder="Projects"></textarea>

    <label>Upload Profile Image</label>
    <input type="file" name="photo" accept="image/*">

    <select name="template" required>
        <option value="professional">Professional Template</option>
        <option value="developer">Developer Template</option>
        <option value="creative">Creative Template</option>
        <option value="executive">Executive Template</option>
        <option value="student">Student Template</option>
    </select>

    <button type="submit">Generate Resume</button>
</form>
</div>

</body>
</html>
"""

BASE_STYLE = """
<style>
.photo {
    width:120px;
    height:120px;
    object-fit:cover;
    border-radius:50%;
    border:3px solid white;
}
.content { white-space:pre-wrap; line-height:1.6; }
</style>
"""

PROFESSIONAL_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Professional Resume</title>
""" + BASE_STYLE + """
<style>
body { font-family:Arial; margin:40px; color:#222; }
.resume { max-width:900px; margin:auto; border:1px solid #ddd; }
.header { background:#0A66C2; color:white; padding:25px; display:flex; gap:20px; align-items:center; }
.body { padding:25px; }
</style>
</head>
<body>
<div class="resume">
    <div class="header">
        {% if photo %}
        <img src="{{ photo }}" class="photo">
        {% endif %}
        <div>
            <h1>{{ name }}</h1>
            <p>{{ email }} | {{ phone }} | {{ role }}</p>
        </div>
    </div>
    <div class="body content">{{ resume }}</div>
</div>
</body>
</html>
"""

DEVELOPER_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Developer Resume</title>
""" + BASE_STYLE + """
<style>
body { font-family:Arial; margin:0; color:#222; }
.resume { display:flex; max-width:1000px; margin:40px auto; border:1px solid #ddd; }
.sidebar { width:280px; background:#1f2937; color:white; padding:25px; }
.main { flex:1; padding:25px; }
</style>
</head>
<body>
<div class="resume">
    <div class="sidebar">
        {% if photo %}
        <img src="{{ photo }}" class="photo">
        {% endif %}
        <h1>{{ name }}</h1>
        <p>{{ role }}</p>
        <hr>
        <p>{{ email }}</p>
        <p>{{ phone }}</p>
    </div>
    <div class="main content">{{ resume }}</div>
</div>
</body>
</html>
"""

CREATIVE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Creative Resume</title>
""" + BASE_STYLE + """
<style>
body { font-family:Georgia; background:#fff7ed; margin:40px; }
.resume { max-width:900px; margin:auto; background:white; padding:30px; border-left:10px solid #f97316; }
.header { display:flex; gap:20px; align-items:center; color:#f97316; }
.photo { border-color:#f97316; }
</style>
</head>
<body>
<div class="resume">
    <div class="header">
        {% if photo %}
        <img src="{{ photo }}" class="photo">
        {% endif %}
        <div>
            <h1>{{ name }}</h1>
            <h3>{{ role }}</h3>
            <p>{{ email }} | {{ phone }}</p>
        </div>
    </div>
    <hr>
    <div class="content">{{ resume }}</div>
</div>
</body>
</html>
"""

EXECUTIVE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Executive Resume</title>
""" + BASE_STYLE + """
<style>
body { font-family:'Times New Roman'; margin:40px; color:#111; }
.resume { max-width:900px; margin:auto; padding:35px; border:2px solid #111; }
.header { text-align:center; }
.header h1 { letter-spacing:2px; }
.photo { border-color:#111; }
</style>
</head>
<body>
<div class="resume">
    <div class="header">
        {% if photo %}
        <img src="{{ photo }}" class="photo">
        {% endif %}
        <h1>{{ name }}</h1>
        <h3>{{ role }}</h3>
        <p>{{ email }} | {{ phone }}</p>
    </div>
    <hr>
    <div class="content">{{ resume }}</div>
</div>
</body>
</html>
"""

STUDENT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>Student Resume</title>
""" + BASE_STYLE + """
<style>
body { font-family:Arial; background:#eef2ff; margin:40px; }
.resume { max-width:900px; margin:auto; background:white; padding:30px; border-radius:15px; }
.header { background:#4f46e5; color:white; padding:20px; border-radius:10px; display:flex; gap:20px; align-items:center; }
</style>
</head>
<body>
<div class="resume">
    <div class="header">
        {% if photo %}
        <img src="{{ photo }}" class="photo">
        {% endif %}
        <div>
            <h1>{{ name }}</h1>
            <p>{{ role }}</p>
            <p>{{ email }} | {{ phone }}</p>
        </div>
    </div>
    <div class="content">{{ resume }}</div>
</div>
</body>
</html>
"""

templates = {
    "professional": PROFESSIONAL_TEMPLATE,
    "developer": DEVELOPER_TEMPLATE,
    "creative": CREATIVE_TEMPLATE,
    "executive": EXECUTIVE_TEMPLATE,
    "student": STUDENT_TEMPLATE
}


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        role = request.form["role"]
        skills = request.form["skills"]
        education = request.form["education"]
        projects = request.form["projects"]
        template = request.form["template"]

        companies = request.form.getlist("company[]")
        job_titles = request.form.getlist("job_title[]")
        durations = request.form.getlist("duration[]")
        responsibilities = request.form.getlist("responsibility[]")

        experience_text = ""
        for i in range(len(companies)):
            experience_text += f"""
Company: {companies[i]}
Job Title: {job_titles[i]}
Duration: {durations[i]}
Responsibilities: {responsibilities[i]}

"""

        photo = None
        image_file = request.files.get("photo")

        if image_file and image_file.filename:
            image_data = base64.b64encode(image_file.read()).decode("utf-8")
            mime_type = image_file.content_type
            photo = f"data:{mime_type};base64,{image_data}"

        prompt = f"""
Create a professional ATS-friendly resume.

Use this format:

PROFESSIONAL SUMMARY

SKILLS

WORK EXPERIENCE

PROJECTS

EDUCATION

ACHIEVEMENTS

Do not use markdown symbols like **.

Candidate Details:
Name: {name}
Email: {email}
Phone: {phone}
Target Role: {role}
Skills: {skills}
Experience:
{experience_text}
Education: {education}
Projects: {projects}
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.4
        )

        resume = response.choices[0].message.content

        return render_template_string(
            templates[template],
            name=name,
            email=email,
            phone=phone,
            role=role,
            resume=resume,
            photo=photo
        )

    return render_template_string(FORM_HTML)


if __name__ == "__main__":
    app.run(debug=True)