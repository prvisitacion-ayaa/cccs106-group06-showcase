
import sqlite3
from app.database.database import get_connection


def create_resource(
    user_id,
    title,
    subject,
    topic,
    course,
    description,
    file_path=None,
    file_paths=None,
):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        
        if file_paths is None:
            file_paths = []
            
            if file_path:
                file_paths.append({
                    "path": file_path,
                    "name": None,
                    "size": None
                })
                
        if not file_paths:
            return {
                "success": False,
                "message": "At least one file must be provided."
            }
            
        if len(file_paths) > 5:
            return {
                "success": False,
                "message": "You can upload a maximum of 5 files."
            }
            
        for file in file_paths:
            
            if not file.get("path"):
                return {
                    "success": False,
                    "message": "File path is required for each file."
                }
            
        first_file_path = file_paths[0]["path"]

        cursor.execute(
            """
            INSERT INTO notes (
                user_id,
                title,
                subject,
                topic,
                course,
                description,
                file_path,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                title,
                subject,
                topic,
                course,
                description,
                first_file_path,
                "pending"
            )
        )
        
        note_id = cursor.lastrowid
        
        for file in file_paths:
            cursor.execute(
                """
                INSERT INTO note_files (
                    note_id,
                    file_path,
                    original_filename,
                    file_size
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    note_id,
                    file["path"],
                    file.get("name"),
                    file.get("size")
                )
            )

        connection.commit()

        return {
            "success": True,
            "resource_id": note_id,
            "message": "Resource submitted for moderation."
        }

    except sqlite3.Error as error:
        connection.rollback()
        
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()

def get_resource_files(note_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                file_path,
                original_filename,
                file_size
            FROM note_files
            WHERE note_id = ?
            ORDER BY id ASC
            """,
            (note_id,)
        )
        
        rows = cursor.fetchall()
        
        if not rows:
            cursor.execute(
                """
                SELECT  file_path
                FROM  notes
                WHERE id = ?
                """,
                (note_id,)
            )
            
            old_file = cursor.fetchone()
            
            if old_file and  old_file[0]:
                return [{
                    "file_path": old_file[0],
                    "original_filename": None,
                    "file_size": None
                }]
                
        return [
            {
                "file_path": row[0],
                "original_filename": row[1],
                "file_size": row[2]
            }
            for row in rows
        ]
        
    except sqlite3.Error as error:
        print("Error retrieving resource files:", error)
        return []
    
    finally:
        connection.close()

def get_resources_by_user(user_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                id,
                title,
                subject,
                topic,
                course,
                description,
                file_path,
                status,
                created_at
            FROM notes
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    except sqlite3.Error as error:
        print("Error retrieving resources:", error)
        return []
    
    finally:
        connection.close()
        
def get_approved_resources():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                notes.id,
                notes.title,
                notes.subject,
                notes.topic,
                notes.course,
                notes.description,
                notes.file_path,
                notes.status,
                notes.created_at,
                users.full_name AS uploader
            FROM notes
            JOIN users
                ON notes.user_id = users.id
            WHERE notes.status = 'approved'
            ORDER BY notes.created_at DESC
            """
        )

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    except sqlite3.Error as error:
        print("Error retrieving approved resources:", error)
        return []

    finally:
        connection.close()
        
def search_approved_resources(query):
    connection = get_connection()
    
    try:
        cursor = connection.cursor()
        
        keyword = f"%{query.strip()}%"
        
        cursor.execute(
            """
            SELECT
                notes.id,
                notes.title,
                notes.subject,
                notes.topic,
                notes.course,
                notes.description,
                notes.file_path,
                notes.status,
                notes.created_at,
                users.full_name AS uploader
            FROM notes
            JOIN users
                ON notes.user_id = users.id
            WHERE notes.status = 'approved' AND (
                notes.title LIKE ? OR
                notes.subject LIKE ? OR
                notes.topic LIKE ? OR
                notes.course LIKE ? OR
                notes.description LIKE ?
            )
            ORDER BY notes.created_at DESC
            """,
            (keyword, keyword, keyword, keyword, keyword)
        )

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    except sqlite3.Error as error:
        print("Error searching approved resources:", error)
        return []

    finally:
        connection.close()

def save_note_evaluation(
    note_id,
    accuracy_score=None,
    assessment_label=None,
    evaluation_summary=None,
    supported_information=None,
    insufficiently_supported_information=None,
    reference_materials=None
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO note_evaluations (
                note_id,
                accuracy_score,
                assessment_label,
                evaluation_summary,
                supported_information,
                insufficiently_supported_information,
                reference_materials
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                note_id,
                accuracy_score,
                assessment_label,
                evaluation_summary,
                supported_information,
                insufficiently_supported_information,
                reference_materials
            )
        )

        connection.commit()

        return {
            "success": True,
            "evaluation_id": cursor.lastrowid,
            "message": "Note evaluation saved successfully."
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()
        
def get_note_evaluations(note_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                id,
                note_id,
                accuracy_score,
                assessment_label,
                evaluation_summary,
                supported_information,
                insufficiently_supported_information,
                reference_materials,
                evaluated_at
            FROM note_evaluations
            WHERE note_id = ?
            ORDER BY evaluated_at DESC, id DESC
            """,
            (note_id,)
        )

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    except sqlite3.Error as error:
        print("Error retrieving note evaluations:", error)
        return []

    finally:
        connection.close()
    
def moderate_resource(note_id, admin_id, decision, remarks=None):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Validate moderation decision
        if decision not in ("approved", "rejected"):
            return {
                "success": False,
                "message": "Invalid moderation decision."
            }

        # Verify that the user is an admin
        cursor.execute(
            "SELECT role FROM users WHERE id = ?",
            (admin_id,)
        )

        admin = cursor.fetchone()

        if admin is None or admin[0] != "admin":
            return {
                "success": False,
                "message": "Only administrators can moderate resources."
            }

        # Check whether the note exists
        cursor.execute(
            "SELECT id FROM notes WHERE id = ?",
            (note_id,)
        )

        if cursor.fetchone() is None:
            return {
                "success": False,
                "message": "Resource not found."
            }

        # Update the note status
        cursor.execute(
            """
            UPDATE notes
            SET status = ?
            WHERE id = ?
            """,
            (decision, note_id)
        )

        # Save moderation history
        cursor.execute(
            """
            INSERT INTO moderation_records (
                note_id,
                admin_id,
                decision,
                remarks
            )
            VALUES (?, ?, ?, ?)
            """,
            (note_id, admin_id, decision, remarks)
        )

        connection.commit()

        return {
            "success": True,
            "moderation_id": cursor.lastrowid,
            "message": "Resource moderated successfully."
        }

    except sqlite3.Error as error:
        connection.rollback()

        return {
            "success": False,
            "message": str(error)
        }
        
    finally:
        connection.close()

def get_moderation_history(note_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                moderation_records.id,
                moderation_records.note_id,
                moderation_records.admin_id,
                users.full_name AS admin_name,
                moderation_records.decision,
                moderation_records.remarks,
                moderation_records.moderated_at
            FROM moderation_records
            LEFT JOIN users
                ON moderation_records.admin_id = users.id
            WHERE moderation_records.note_id = ?
            ORDER BY moderation_records.moderated_at DESC,
                     moderation_records.id DESC
            """,
            (note_id,)
        )

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    except sqlite3.Error as error:
        print("Error retrieving moderation history:", error)
        return []

    finally:
        connection.close()
        