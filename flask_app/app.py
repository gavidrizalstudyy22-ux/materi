from flask import Flask, render_template, request, redirect, send_from_directory
from infrastructure.sqlite_db.conek import get_connection
from infrastructure.sqlite_db.repositories.materi_repository_sqlite import MateriRepositorySQLite
from application.usecase import MateriUseCase
import os

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"

@app.route("/dosen/materi", methods=["GET","POST"])
def dosen_materi():
    conn = get_connection()
    uc = MateriUseCase(MateriRepositorySQLite(conn))

    if request.method == "POST":
        file = request.files["file"]
        filename = ""

        if file and file.filename:
            filename = file.filename
            file.save(os.path.join(UPLOAD_FOLDER, filename))

        data = (
            request.form["matakuliah"],
            request.form["judul"],
            request.form["deskripsi"],
            request.form["tipe"],
            filename,
            request.form["link"]
        )

        uc.tambah(data)
        return redirect("/dosen/materi")

    materi = uc.lihat_semua()
    return render_template("dosen_materi.html", materi=materi)

@app.route("/siswa/matakuliah")
def siswa_matakuliah():
    uc = MateriUseCase(
        MateriRepositorySQLite(get_connection())
    )
    data = uc.lihat_semua()
    mk = sorted(set([m["matakuliah"] for m in data]))
    return render_template("siswa_matakuliah.html", matakuliah=mk)

@app.route("/siswa/materi/<mk>")
def siswa_materi(mk):
    uc = MateriUseCase(
        MateriRepositorySQLite(get_connection())
    )
    data = uc.materi_per_matakuliah(mk)
    return render_template("siswa_materi.html", materi=data)

@app.route("/download/<filename>")
def download(filename):
    return send_from_directory("uploads", filename, as_attachment=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/view/<filename>")
def view_file(filename):
    return send_from_directory(
        "uploads",
        filename,
        as_attachment=False
    )
