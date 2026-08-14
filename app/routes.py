from pathlib import Path
import uuid

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
    jsonify,
)

from src.database import SessionLocal
from src.models import Person, AudioSubmission

from app.audio_utils import extract_audio_metadata


main = Blueprint("main", __name__)


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

UPLOAD_FOLDER = PROJECT_ROOT / "audio" / "uploads"

UPLOAD_FOLDER.mkdir(
    parents=True,
    exist_ok=True,
)


# ---------------------------------------------------------
# Allowed audio extensions
# ---------------------------------------------------------

ALLOWED_EXTENSIONS = {
    "wav",
    "mp3",
    "m4a",
    "ogg",
    "flac",
}


def allowed_file(filename):
    """
    Check whether the uploaded file has
    an allowed audio extension.
    """

    if "." not in filename:
        return False

    extension = filename.rsplit(
        ".",
        1
    )[1].lower()

    return extension in ALLOWED_EXTENSIONS


# ---------------------------------------------------------
# Home / Upload page
# ---------------------------------------------------------

@main.route("/", methods=["GET"])
def upload_page():

    return render_template(
        "upload.html"
    )


# ---------------------------------------------------------
# Upload audio
# ---------------------------------------------------------

@main.route(
    "/upload",
    methods=["POST"]
)
def upload_audio():

    name = request.form.get(
        "name",
        ""
    ).strip()

    phone = request.form.get(
        "phone",
        ""
    ).strip()

    audio_file = request.files.get(
        "audio"
    )

    # -----------------------------------------------------
    # Validate name
    # -----------------------------------------------------

    if not name:

        flash(
            "Please enter your name."
        )

        return redirect(
            url_for("main.upload_page")
        )

    # -----------------------------------------------------
    # Validate phone
    # -----------------------------------------------------

    if not phone:

        flash(
            "Please enter your phone number."
        )

        return redirect(
            url_for("main.upload_page")
        )

    # -----------------------------------------------------
    # Validate audio
    # -----------------------------------------------------

    if (
        audio_file is None
        or audio_file.filename == ""
    ):

        flash(
            "Please select an audio file."
        )

        return redirect(
            url_for("main.upload_page")
        )

    if not allowed_file(
        audio_file.filename
    ):

        flash(
            "Unsupported audio format."
        )

        return redirect(
            url_for("main.upload_page")
        )

    # -----------------------------------------------------
    # Generate safe unique filename
    # -----------------------------------------------------

    original_extension = (
        audio_file.filename
        .rsplit(".", 1)[1]
        .lower()
    )

    unique_filename = (
        f"{uuid.uuid4().hex}."
        f"{original_extension}"
    )

    file_path = (
        UPLOAD_FOLDER
        / unique_filename
    )

    # -----------------------------------------------------
    # Save audio
    # -----------------------------------------------------

    audio_file.save(
        file_path
    )

    # -----------------------------------------------------
    # Extract audio metadata
    # -----------------------------------------------------

    try:

        metadata = (
            extract_audio_metadata(
                file_path
            )
        )

    except Exception as error:

        # Remove invalid file
        if file_path.exists():
            file_path.unlink()

        flash(
            f"Could not process audio: {error}"
        )

        return redirect(
            url_for("main.upload_page")
        )

    # -----------------------------------------------------
    # Database
    # -----------------------------------------------------

    session = SessionLocal()

    try:

        # -------------------------------------------------
        # Find existing person
        # -------------------------------------------------

        normalized_phone = (
            "".join(
                character
                for character in phone
                if character.isdigit()
            )
        )

        if (
            normalized_phone.startswith("91")
            and len(normalized_phone) == 12
        ):
            normalized_phone = (
                normalized_phone[2:]
            )

        if (
            normalized_phone.startswith("0")
            and len(normalized_phone) == 11
        ):
            normalized_phone = (
                normalized_phone[1:]
            )

        person = (
            session.query(Person)
            .filter(
                Person.phone
                == normalized_phone
            )
            .first()
        )

        # -------------------------------------------------
        # Create person if not already present
        # -------------------------------------------------

        if person is None:

            normalized_name = (
                " ".join(
                    name.lower().split()
                )
            )

            person = Person(
                name=name,
                normalized_name=normalized_name,
                phone=normalized_phone,
            )

            session.add(person)

            session.flush()

        # -------------------------------------------------
        # Create audio submission
        # -------------------------------------------------

        submission = AudioSubmission(
            person_id=person.id,
            filename=audio_file.filename,
            file_path=str(
                file_path.relative_to(
                    PROJECT_ROOT
                )
            ),
            duration_seconds=metadata[
                "duration_seconds"
            ],
            sample_rate_khz=metadata[
                "sample_rate_khz"
            ],
            bitrate_kbps=metadata[
                "bitrate_kbps"
            ],
            loudness_db=metadata[
                "loudness_db"
            ],
        )

        session.add(
            submission
        )

        session.commit()

        flash(
            "Audio uploaded successfully!"
        )

    except Exception:

        session.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

    finally:

        session.close()

    return redirect(
        url_for(
            "main.submissions"
        )
    )


# ---------------------------------------------------------
# Submissions page
# ---------------------------------------------------------

@main.route(
    "/submissions",
    methods=["GET"]
)
def submissions():

    session = SessionLocal()

    try:

        submissions = (
            session.query(
                AudioSubmission
            )
            .order_by(
                AudioSubmission.created_at.desc()
            )
            .all()
        )

        return render_template(
            "submissions.html",
            submissions=submissions,
        )

    finally:

        session.close()


# ---------------------------------------------------------
# Serve uploaded audio
# ---------------------------------------------------------

@main.route(
    "/audio/<filename>"
)
def serve_audio(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename,
    )

# ---------------------------------------------------------
# API: Get people
# ---------------------------------------------------------

@main.route(
    "/api/people",
    methods=["GET"]
)
def api_people():

    session = SessionLocal()

    try:

        people = (
            session.query(Person)
            .order_by(Person.id)
            .all()
        )

        result = []

        for person in people:

            result.append({
                "id": person.id,
                "name": person.name,
                "email": person.email,
                "phone": person.phone,
                "city": person.city,
                "skills": person.skills,
                "skill_category": person.skill_category,
            })

        return jsonify(result)

    finally:

        session.close()


# ---------------------------------------------------------
# API: Update skill category
# ---------------------------------------------------------

@main.route(
    "/api/people/<int:person_id>/category",
    methods=["PATCH"]
)
def api_update_category(person_id):

    data = request.get_json(
        silent=True
    ) or {}

    category = data.get(
        "skill_category"
    )

    if not category:

        return jsonify({
            "error": "skill_category is required"
        }), 400

    session = SessionLocal()

    try:

        person = (
            session.query(Person)
            .filter(
                Person.id == person_id
            )
            .first()
        )

        if person is None:

            return jsonify({
                "error": "Person not found"
            }), 404

        person.skill_category = category

        session.commit()

        return jsonify({
            "success": True,
            "person_id": person.id,
            "skill_category": person.skill_category,
        })

    except Exception:

        session.rollback()
        raise

    finally:

        session.close()
