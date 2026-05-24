import os

from flask import Flask, flash, redirect, render_template, request, url_for

from config import SECRET_KEY
from models import (
    categories_for,
    dashboard_counts,
    deleted_people,
    get_person,
    init_db,
    list_people,
    save_person,
    soft_delete,
    undo_delete,
)


app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY

SECTIONS = {
    "members": {
        "kind": "member",
        "title": "Members",
        "single": "member",
        "category_label": "Member group",
        "category_placeholder": "Family, tenant, owner...",
    },
    "employees": {
        "kind": "employee",
        "title": "Employees",
        "single": "employee",
        "category_label": "Work category",
        "category_placeholder": "Plumber, electrician, cleaner...",
    },
}


@app.before_request
def prepare_database():
    init_db()


def get_section_or_404(section):
    if section not in SECTIONS:
        return None
    return SECTIONS[section]


@app.route("/")
def home():
    return redirect(url_for("dashboard"))


@app.route("/admin")
def dashboard():
    return render_template(
        "admin/dashboard.html",
        counts=dashboard_counts(),
        deleted=deleted_people(),
    )


@app.route("/admin/<section>")
def records(section):
    meta = get_section_or_404(section)
    if not meta:
        flash("That admin section does not exist.", "error")
        return redirect(url_for("dashboard"))
    return render_template(
        "admin/records.html",
        section=section,
        meta=meta,
        records=list_people(meta["kind"]),
    )


@app.route("/admin/<section>/new", methods=["GET", "POST"])
def create_record(section):
    meta = get_section_or_404(section)
    if not meta:
        flash("That admin section does not exist.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        try:
            save_person(meta["kind"], request.form)
            flash(f"{meta['single'].title()} saved.", "success")
            return redirect(url_for("records", section=section))
        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "employees/from.html",
        section=section,
        meta=meta,
        record=None,
        categories=categories_for(meta["kind"]),
    )


@app.route("/admin/<section>/<int:person_id>/edit", methods=["GET", "POST"])
def edit_record(section, person_id):
    meta = get_section_or_404(section)
    if not meta:
        flash("That admin section does not exist.", "error")
        return redirect(url_for("dashboard"))

    record = get_person(person_id)
    if not record or record["kind"] != meta["kind"] or record["deleted_at"]:
        flash("That record could not be found.", "error")
        return redirect(url_for("records", section=section))

    if request.method == "POST":
        try:
            save_person(meta["kind"], request.form, person_id)
            flash(f"{meta['single'].title()} updated.", "success")
            return redirect(url_for("records", section=section))
        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "employees/from.html",
        section=section,
        meta=meta,
        record=record,
        categories=categories_for(meta["kind"]),
    )


@app.route("/admin/<section>/<int:person_id>/delete", methods=["POST"])
def delete_record(section, person_id):
    meta = get_section_or_404(section)
    if not meta:
        flash("That admin section does not exist.", "error")
        return redirect(url_for("dashboard"))

    token = soft_delete(person_id, meta["kind"])
    if token:
        flash(f"Record deleted. Undo is available below.", "success")
    else:
        flash("Record could not be deleted.", "error")
    return redirect(url_for("records", section=section))


@app.route("/undo/<token>", methods=["POST"])
def undo(token):
    person = undo_delete(token)
    if person:
        section = "employees" if person["kind"] == "employee" else "members"
        flash(f"{person['name']} restored.", "success")
        return redirect(url_for("records", section=section))
    flash("Nothing to undo for that action.", "error")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "1") == "1",
    )
