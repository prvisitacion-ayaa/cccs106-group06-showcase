import flet as ft
from pathlib import Path
import shutil
import uuid

from app.backend.resources import (
    create_resource,
    get_resources_by_user,
    get_approved_resources,
    search_approved_resources,
)

from app.ui.components import (
    sidebar,
    stat_card,
    section_title,
    note_card,
)


BLUE = "#1455A0"
YELLOW = "#FFD740"

def student_screen(page, show_login, user):
    current_page = "dashboard"

    main_area = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )   

    def change_page(key):
        nonlocal current_page
        current_page = key
        render_page()

    def logout():
        show_login()

    def toggle_theme(e):

        if page.theme_mode == ft.ThemeMode.LIGHT:
            page.theme_mode = ft.ThemeMode.DARK
        else:
            page.theme_mode = ft.ThemeMode.LIGHT

        render_page()

    def render_page():

        main_area.controls.clear()

        if current_page == "dashboard":
            main_area.controls.append(dashboard())

        elif current_page == "browse":
            main_area.controls.append(browse_notes())

        elif current_page == "upload":
            main_area.controls.append(upload_note())

        elif current_page == "my_notes":
            main_area.controls.append(my_notes())

        elif current_page == "saved":
            main_area.controls.append(saved_notes())

        elif current_page == "points":
            main_area.controls.append(learn_points())

        elif current_page == "profile":
            main_area.controls.append(profile())

        page.update()

    def top_bar(title):

        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=25,
                            weight=ft.FontWeight.BOLD,
                            color=(
                                BLUE
                                if page.theme_mode == ft.ThemeMode.LIGHT
                                else ft.Colors.WHITE
                            ),
                        ),
                        ft.Text(
                            "Learn2Earn Student Portal",
                            size=13,
                            color="#71808A",
                        ),
                    ],
                    spacing=2,
                ),
                ft.Container(expand=True),
                ft.IconButton(
                    icon=(
                        ft.Icons.DARK_MODE
                        if page.theme_mode == ft.ThemeMode.LIGHT
                        else ft.Icons.LIGHT_MODE
                    ),
                    tooltip="Switch theme",
                    on_click=toggle_theme,
                ),
                ft.CircleAvatar(
                    content=ft.Text(
                        "S",
                        color=ft.Colors.WHITE,
                    ),
                    bgcolor=BLUE,
                ),
            ],
        )

    def dashboard():

        resources = get_approved_resources()

        recent_resource_controls = []
        
        if resources:
            for resource in resources[:5]:
                
                async def view_resource(e, path=resource["file_path"]):
                    
                    print("VIEW BUTTON CLICKED")
                    print("File path:", path)
                    
                    project_root = Path(__file__).resolve().parents[2]
                    full_path = project_root / path
                    
                    print("Opening resource:", full_path)
                    
                    if full_path.exists():
                        await page.launch_url(full_path.resolve().as_uri())
                    else:
                        print("File not found:", full_path)
                        
                recent_resource_controls.append(
                    note_card(
                        title=resource["title"],
                        subject=resource["subject"] or "General",
                        topic=resource["topic"] or "General",
                        course=resource["course"] or "General",
                        level="Shared Resource",
                        status="Approved",
                        points=0,
                        on_view=view_resource,
                    )
                )
        else:
            recent_resource_controls.append(
                ft.Text(
                    ("No recent learning resources available."),
                    color=ft.Colors.GREY_600,
                )
            )

        return ft.Column(
            controls=[
                top_bar("Dashboard"),

                ft.Container(height=20),

                ft.Text(
                    f"Welcome back, {user.get('full_name', 'Student')}!",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                ),

                ft.Text(
                    "Explore resources, share your notes, and earn Learn Points.",
                    size=13,
                    color="#71808A",
                ),

                ft.Container(height=18),

                ft.Row(
                    controls=[
                        ft.Container(
                            expand=True,
                            content=ft.GestureDetector(
                                on_tap=lambda e: change_page("my_notes"),
                                content=stat_card(
                                    "My Notes",
                                    "12",
                                    ft.Icons.DESCRIPTION_OUTLINED,
                                    "Uploaded resources",
                                ),
                            ),
                        ),
                        
                        ft.Container(
                            expand=True,
                            content=ft.GestureDetector(
                                on_tap=lambda e: change_page("saved"),
                                content=stat_card(
                                    "Saved Notes",
                                    "8",
                                    ft.Icons.BOOKMARK_BORDER,
                                    "Saved resources",
                                ),
                            ),
                        ),
                        
                        ft.Container(
                            expand=True,
                            content=ft.GestureDetector(
                                on_tap=lambda e: change_page("points"),
                                content=stat_card(
                                    "Learn Points",
                                    "150",
                                    ft.Icons.STARS_OUTLINED,
                                    "Current points",
                                ),
                            ),
                        ),
                    ],
                    spacing=15,
                ),

                ft.Container(height=30),

                section_title(
                    "Recent Learning Resources",
                    "Recently available academic materials",
                ),

                ft.Container(height=12),

                *recent_resource_controls,
            ],
            spacing=8,
        )

    def browse_notes():

        search = ft.TextField(
            hint_text="Search by title, subject, or topic...",
            prefix_icon=ft.Icons.SEARCH,
            expand=True,
            border_radius=10,
        )
        
        results_column = ft.Column(
            spacing=12,
        )
        
        async def view_resource(file_path):
            if not file_path:
                print("No file path provided.")
                return
            
            project_root = Path(__file__).resolve().parents[2]
            full_path = project_root / file_path
            
            if full_path.exists():
                await page.launch_url(full_path.resolve().as_uri())
                print("Opening resource:", full_path)
            else:
                print("File not found:", full_path)
                
        def perform_search(e=None):
            
            results = search_approved_resources(search.value or "")
            results_column.controls.clear()
            
            if results:
                results_column.controls.append(
                    ft.Text(
                        f"{len(results)} resource(s) found.",
                        color=ft.Colors.GREY_600,
                    )
                )
                
                for resource in results:
                    results_column.controls.append(
                        note_card(
                            title=resource["title"],
                            subject=resource["subject"] or "General",
                            topic=resource["topic"] or "General",
                            course=resource["course"] or "General",
                            level="Shared Resource",
                            status="Approved",
                            points=0,
                            on_view=lambda e, path=resource["file_path"]: page.run_task(
                                view_resource, path
                            ),
                        )
                    )
            
            else:
                results_column.controls.append(
                    ft.Text(
                        "No resources found.",
                        color=ft.Colors.GREY_600,
                    )
                )
                
            page.update()
            
        perform_search()
        
        return ft.Column(
            controls=[
                top_bar("Browse Notes"),
                
                ft.Container(height=20),
                
                section_title(
                    "Learning Resources",
                    "Search and explore academic materials shared by others.",
                ),
                
                ft.Container(height=15),
                
                ft.Row(
                    controls=[
                        search,
                        ft.ElevatedButton(
                            "Search",
                            icon=ft.Icons.SEARCH,
                            on_click=perform_search,
                            style=ft.ButtonStyle(
                                bgcolor=BLUE,
                                color=ft.Colors.WHITE,
                            ),
                        ),
                    ],
                    spacing=10,
                ),
                
                ft.Container(height=20),
                results_column,
            ],
            spacing=12,
        )

    def upload_note():

        title = ft.TextField(
            label="Resource Title",
            width=500,
        )

        subject = ft.TextField(
            label="Subject",
            width=500,
        )

        topic = ft.TextField(
            label="Topic",
            width=500,
        )

        course = ft.TextField(
            label="Course",
            width=500,
        )

        description = ft.TextField(
            label="Description",
            width=500,
            multiline=True,
            min_lines=3,
            max_lines=5,
        )
        
        
        file_picker = ft.FilePicker()
        
        selected_files =[]
        message = ft.Text("")
        
        file_count = ft.Text(
            "0/5 files selected",
            size=12,
            color=ft.Colors.GREY_600,
        )
        
        selected_files_list = ft.Column(
            spacing=8,
        )
        
        def remove_file(file_index):
            if file_index  < 0 or file_index >= len(selected_files):
                return
            
            removed_file = selected_files.pop(file_index)
            old_file = project_root / removed_file["path"]
            
            if old_file.exists():
                old_file.unlink()
                
            refresh_file_list()
            
            message.value = "File removed successfully."
            message.color = ft.Colors.GREY_700
            
            page.update()
            
        def refresh_file_list():
            selected_files_list.controls.clear()
            
            file_count.value = (
                f"{len(selected_files)}/5 files selected"
            )
            
            if not selected_files:
                selected_files_list.controls.append(
                    ft.Text(
                        "No files selected.",
                        size=13,
                        color=ft.Colors.GREY_600,
                    )
                )
                
            for index, file in enumerate(selected_files):
                
                size_bytes =  file["size"]
                
                if size_bytes >= 1024 * 1024:
                    size_text = (
                        f"{size_bytes / (1024 * 1024):.2f} MB"
                    )
                else:
                    size_text = f"{size_bytes / 1024:.1f} KB"
                    
                selected_files_list.controls.append(
                    ft.Container(
                        width=500,
                        padding=12,
                        border_radius=10,
                        bgcolor="#F0F5FA",
                        border=ft.Border.all(1, "#D5E1ED"),
                        content=ft.Row(
                            controls=[
                                ft.Icon(
                                    ft.Icons.DESCRIPTION_OUTLINED,
                                    color=BLUE,
                                    size=30,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            file["name"],
                                            weight=ft.FontWeight.BOLD,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Text(
                                            size_text,
                                            size=12,
                                            color=ft.Colors.GREY_600,
                                        ),
                                    ],
                                    spacing=3,
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.CLOSE,
                                    icon_color=ft.Colors.RED_400,
                                    tooltip="Remove this file",
                                    on_click=lambda e, i=index: remove_file(i),
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    )
                )
                
        async def choose_file(e):
            
            remaining_slots = 5 - len(selected_files)
            
            if remaining_slots <= 0:
                message.value = "You can upload a maximum of 5 files."
                message.color = ft.Colors.RED_400
                page.update()
                return
            
            files = await file_picker.pick_files(
                allow_multiple=True,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["pdf", "docx", "pptx"]
            )

            if not files:
                return
            
            if len(files) > remaining_slots:
                message.value = (
                    f"You can only select {remaining_slots} more file(s)."
                    "The maximum is 5."
                )
                message.color = ft.Colors.RED_400
                page.update()
                return

            project_root = Path(__file__).resolve().parents[2]

            upload_folder = (
                project_root
                / "uploads"
                / "resources"
                / str(user["id"])
            )

            upload_folder.mkdir(parents=True, exist_ok=True)
            
            added_count = 0
            
            for selected in files:
                
                if not selected.path:
                    message.value = (
                        f"Unable to access {selected.name}."
                    )
                    message.color = ft.Colors.RED_400
                    page.update()
                    continue
                
                if any(
                    file["name"].lower() == selected.name.lower()
                    for file in selected_files
                ):
                    continue

                new_filename = (
                    f"{uuid.uuid4().hex}"
                    f"{Path(selected.name).suffix.lower()}"
                )

                destination = upload_folder / new_filename
            
                try:

                    shutil.copy2(selected.path, destination)
                
                    relative_path = str(
                        destination.relative_to(project_root)
                    )
                
                    selected_files.append({
                        "path": relative_path,
                        "name": selected.name,
                        "size": selected.size or 0
                    })
                
                    added_count += 1
                
                except OSError as  error:
                    message.value = (
                        f"Failed to copy {selected.name}: {error}"
                    )
                    message.color = ft.Colors.RED_400
                
            refresh_file_list()
        
            if added_count > 0:
                message.value = (
                    f"{added_count} file(s) added successfully."
                )
                message.color = ft.Colors.GREEN_700
            
            page.update()

        def submit(e):
      
            if not title.value.strip() or not subject.value.strip():
                message.value = "Please enter the required information."
                message.color = ft.Colors.RED_400

            elif not selected_files:
                message.value = "Please choose a file first."
                message.color = ft.Colors.RED_400

            else:
                result = create_resource(
                    user_id=user["id"],
                    title=title.value.strip(),
                    subject=subject.value.strip(),
                    topic=topic.value.strip(),
                    course=course.value.strip(),
                    description=description.value.strip(),
                    file_paths=selected_files,
                )

                if result["success"]:
                    message.value = (
                        "Resource submitted successfully for moderation! "
                        "Approved contributions may earn Learn Points."
                    )
                    message.color = ft.Colors.GREEN_700

                    title.value = ""
                    subject.value = ""
                    topic.value = ""
                    course.value = ""
                    description.value = ""

                    selected_files.clear()
                    refresh_file_list()

                else:
                    message.value = (
                        "Failed to save resource: " + result["message"]
                    )
                    message.color = ft.Colors.RED_400

            page.update()

        refresh_file_list()

        return ft.Column(
            controls=[
                top_bar("Upload Note"),

                ft.Container(height=20),

                section_title(
                    "Upload Learning Resource",
                    "Submit academic material for review.",
                ),

                ft.Container(height=15),

                title,
                subject,
                topic,
                course,
                description,

                ft.Text(
                    "Attachments",
                    weight=ft.FontWeight.BOLD,
                    size=14,
                ),
                
                ft.Container(
                    width=500,
                    padding=20,
                    border=ft.Border.all(1,"#D5E1ED"),
                    border_radius=12,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.CLOUD_UPLOAD_OUTLINED,
                                size=40,
                                color=BLUE,
                            ),
                            ft.Text(
                                "Choose files to upload",
                                weight=ft.FontWeight.BOLD,
                                size=15,
                            ),
                            ft.Text(
                                "Supported formats: PDF, DOCX, PPTX",
                                size=12,
                                color=ft.Colors.GREY_600,
                            ),
                            ft.OutlinedButton(
                                "Browse Files",
                                icon=ft.Icons.FOLDER_OPEN,
                                on_click=choose_file,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                ),
                selected_files_list,

                ft.ElevatedButton(
                    "Submit for Review",
                    icon=ft.Icons.SEND,
                    width=500,
                    on_click=submit,
                    style=ft.ButtonStyle(
                        bgcolor=BLUE,
                        color=ft.Colors.WHITE,
                    ),
                ),

                message,
            ],
            spacing=12,
        )

    
    def my_notes():

        resources = get_resources_by_user(user["id"])

        note_controls = [
            top_bar("My Notes"),

            ft.Container(height=20),

            section_title(
                "My Learning Resources",
                "Manage your submitted academic materials.",
            ),

            ft.Container(height=15),
        ]

        if resources:

            for resource in resources:

                note_controls.append(
                    note_card(
                        title=resource["title"],
                        subject=resource["subject"] or "General",
                        topic=resource["topic"] or "General",
                        course=resource["course"] or user.get("course", ""),
                        level=user.get("year_level", ""),
                        status=resource["status"].capitalize(),
                        points=0,
                    )
                )

        else:

            note_controls.append(
                ft.Container(
                    padding=20,
                    content=ft.Text(
                        "You haven't submitted any learning resources yet.",
                        color=ft.Colors.GREY_600,
                    ),
                )
            )

        return ft.Column(
            controls=note_controls,
            spacing=12,
        )

    def saved_notes():

        return ft.Column(
            controls=[
                top_bar("Saved Notes"),

                ft.Container(height=20),

                section_title(
                    "Saved Learning Resources",
                    "Resources you saved for later study.",
                ),

                ft.Container(height=15),

                note_card(
                    "Computer Networks Reviewer",
                    "Networking",
                    "Network Fundamentals",
                    "BSCS",
                    "2nd Year",
                    points=20,
                ),

                note_card(
                    "Database Management Notes",
                    "Database",
                    "SQL Fundamentals",
                    "BSCS",
                    "2nd Year",
                    points=15,
                ),
            ],
            spacing=12,
        )

    def learn_points():

        return ft.Column(
            controls=[
                top_bar("Learn Points"),

                ft.Container(height=20),

                ft.Container(
                    padding=25,
                    bgcolor="#FFF8D8",
                    border_radius=15,
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.STARS,
                                color="#C79500",
                                size=45,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "150 Learn Points",
                                        size=25,
                                        weight=ft.FontWeight.BOLD,
                                        color="#9A7300",
                                    ),
                                    ft.Text(
                                        "Earn points by contributing valuable academic resources.",
                                        size=13,
                                        color="#806A2B",
                                    ),
                                ],
                            ),
                        ],
                        spacing=15,
                    ),
                ),

                ft.Container(height=25),

                section_title(
                    "Contribution History",
                    "Your recent Learn Points activity.",
                ),

                ft.Container(height=12),

                ft.ListTile(
                    leading=ft.Icon(
                        ft.Icons.ADD_CIRCLE_OUTLINE,
                        color=ft.Colors.GREEN_600,
                    ),
                    title=ft.Text(
                        "Python Programming Reviewer"
                    ),
                    subtitle=ft.Text(
                        "Approved contribution"
                    ),
                    trailing=ft.Text(
                        "+10",
                        color=ft.Colors.GREEN_700,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),

                ft.ListTile(
                    leading=ft.Icon(
                        ft.Icons.ADD_CIRCLE_OUTLINE,
                        color=ft.Colors.GREEN_600,
                    ),
                    title=ft.Text(
                        "Database Management Notes"
                    ),
                    subtitle=ft.Text(
                        "Approved contribution"
                    ),
                    trailing=ft.Text(
                        "+15",
                        color=ft.Colors.GREEN_700,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),

                ft.Container(height=20),

                section_title(
                    "Premium Feature Redemption",
                    "Learn Points may unlock selected in-platform features.",
                ),
            ],
            spacing=5,
        )

    def profile():

        return ft.Column(
            controls=[
                top_bar("Profile"),

                ft.Container(height=20),

                ft.Container(
                    padding=25,
                    bgcolor=ft.Colors.WHITE,
                    border_radius=15,
                    border=ft.Border.all(1, "#E1E7ED"),
                    content=ft.Column(
                        controls=[
                            ft.CircleAvatar(
                                radius=40,
                                bgcolor=BLUE,
                                content=ft.Text(
                                    user.get("full_name", "S")[0].upper(),
                                    size=25,
                                    color=ft.Colors.WHITE,
                                ),
                            ),
                            ft.Text(
                                user.get("full_name", "Student User"),
                                size=22,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                user.get("email", "No email available"),
                                color="#71808A",
                            ),
                            ft.Divider(),
                            ft.ListTile(
                                leading=ft.Icon(ft.Icons.SCHOOL),
                                title=ft.Text("Course"),
                                subtitle=ft.Text(user.get("course", "Not provided")),
                            ),
                            ft.ListTile(
                                leading=ft.Icon(ft.Icons.NUMBERS),
                                title=ft.Text("Year Level"),
                                subtitle=ft.Text(user.get("year_level", "Not provided")),
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            ],
            spacing=10,
        )

    render_page()

    return ft.Row(
        controls=[
            sidebar(
                change_page,
                logout,
                admin=False,
            ),

            ft.Container(
                expand=True,
                padding=30,
                content=main_area,
            ),
        ],
        expand=True,
    )