import flet as ft

from components import sidebar, stat_card, section_title, note_card


BLUE = "#1455A0"
YELLOW = "#FFD740"


def student_screen(page, show_login):
    current_page = "dashboard"
    learn_point_balance = 150

    # Sample front-end content for the prototype.
    sample_resources = [
        {
            "title": "Python Programming Reviewer",
            "subject": "Programming",
            "topic": "Python Basics",
            "course": "BSCS",
            "level": "1st Year",
            "points": 10,
            "relevance": "Most Relevant",
        },
        {
            "title": "Database Management Notes",
            "subject": "Database",
            "topic": "SQL Fundamentals",
            "course": "BSCS",
            "level": "2nd Year",
            "points": 15,
            "relevance": "Relevant",
        },
        {
            "title": "Computer Networks Reviewer",
            "subject": "Networking",
            "topic": "Network Fundamentals",
            "course": "BSCS",
            "level": "2nd Year",
            "points": 20,
            "relevance": "Related Resource",
        },
    ]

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
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        render_page()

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
                    content=ft.Text("S", color=ft.Colors.WHITE),
                    bgcolor=BLUE,
                ),
            ]
        )

    def resource_card(item, relevance=False):
        controls = []

        if relevance:
            controls.append(
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.AUTO_AWESOME,
                            color="#C79500",
                            size=16,
                        ),
                        ft.Text(
                            item["relevance"],
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color="#9A7300",
                        ),
                        ft.Container(expand=True),
                        ft.Text(
                            "Search relevance preview",
                            size=11,
                            color="#71808A",
                        ),
                    ]
                )
            )

        controls.append(
            note_card(
                item["title"],
                item["subject"],
                item["topic"],
                item["course"],
                item["level"],
                points=item["points"],
            )
        )

        return ft.Column(
            controls=controls,
            spacing=5,
        )

    # ==========================================
    # DASHBOARD
    # ==========================================

    def dashboard():
        return ft.Column(
            controls=[
                top_bar("Dashboard"),

                ft.Container(height=20),

                ft.Text(
                    "Welcome back, Student!",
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
                        stat_card(
                            "My Notes",
                            "12",
                            ft.Icons.DESCRIPTION_OUTLINED,
                            "Uploaded resources",
                        ),
                        stat_card(
                            "Saved Notes",
                            "8",
                            ft.Icons.BOOKMARK_BORDER,
                            "Saved resources",
                        ),
                        stat_card(
                            "Learn Points",
                            str(learn_point_balance),
                            ft.Icons.STARS_OUTLINED,
                            "Current points",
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

                resource_card(sample_resources[0]),
                resource_card(sample_resources[1]),
            ],
            spacing=8,
        )

    # ==========================================
    # BROWSE NOTES
    # ==========================================

    def browse_notes():
        search = ft.TextField(
            hint_text="Search by title, subject, topic, or course...",
            prefix_icon=ft.Icons.SEARCH,
            expand=True,
            border_radius=10,
        )

        results = ft.Column(spacing=12)

        result_count = ft.Text(
            "Showing sample learning resources.",
            size=12,
            color="#71808A",
        )

        def show_results(e=None):
            query = (search.value or "").strip().lower()

            results.controls.clear()
            matches = []

            for item in sample_resources:
                searchable = " ".join([
                    item["title"],
                    item["subject"],
                    item["topic"],
                    item["course"],
                    item["level"],
                ]).lower()

                if not query or query in searchable:
                    matches.append(item)

            for item in matches:
                results.controls.append(
                    resource_card(item, relevance=True)
                )

            result_count.value = (
                f"{len(matches)} sample resource(s) found."
            )

            if not matches:
                results.controls.append(
                    ft.Text(
                        "No matching sample resources found. Try another keyword."
                    )
                )

            page.update()

        search.on_submit = show_results
        show_results()

        return ft.Column(
            controls=[
                top_bar("Browse Notes"),

                ft.Container(height=20),

                section_title(
                    "Learning Resources",
                    "Search and explore shared academic materials. Results below are sample UI data.",
                ),

                ft.Container(height=15),

                ft.Row(
                    controls=[
                        search,
                        ft.ElevatedButton(
                            "Search",
                            icon=ft.Icons.SEARCH,
                            on_click=show_results,
                            style=ft.ButtonStyle(
                                bgcolor=BLUE,
                                color=ft.Colors.WHITE,
                            ),
                        ),
                    ],
                    spacing=10,
                ),

                result_count,
                results,
            ],
            spacing=12,
        )

    # ==========================================
    # UPLOAD NOTE
    # ==========================================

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
            label="Course / Program",
            width=500,
        )

        learning_level = ft.Dropdown(
            label="Learning Level",
            width=500,
            options=[
                ft.dropdown.Option("1st Year"),
                ft.dropdown.Option("2nd Year"),
                ft.dropdown.Option("3rd Year"),
                ft.dropdown.Option("4th Year"),
                ft.dropdown.Option("Other"),
            ],
        )

        description = ft.TextField(
            label="Description",
            width=500,
            multiline=True,
            min_lines=3,
            max_lines=5,
        )

        message = ft.Text("")

        selected_file = ft.Text(
            "No file selected.",
            size=12,
            color="#71808A",
        )

        def choose_file(e):
            message.value = (
                "File selection will be connected when the upload functionality is implemented."
            )
            message.color = ft.Colors.BLUE_600
            page.update()

        def submit(e):
            if (
                not title.value
                or not subject.value
                or not course.value
                or not learning_level.value
            ):
                message.value = "Please complete the required fields."
                message.color = ft.Colors.RED_400
            else:
                message.value = (
                    "Resource details are ready for review in this UI prototype. "
                    "Actual file storage and submission require backend integration."
                )
                message.color = ft.Colors.GREEN_700

            page.update()

        return ft.Column(
            controls=[
                top_bar("Upload Note"),

                ft.Container(height=20),

                section_title(
                    "Upload Learning Resource",
                    "Provide the resource details and submit academic material for review.",
                ),

                ft.Container(height=15),

                title,
                subject,
                topic,
                course,
                learning_level,
                description,

                ft.ElevatedButton(
                    "Choose File",
                    icon=ft.Icons.UPLOAD_FILE,
                    width=500,
                    on_click=choose_file,
                ),

                selected_file,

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

    # ==========================================
    # MY NOTES
    # ==========================================

    def my_notes():
        return ft.Column(
            controls=[
                top_bar("My Notes"),

                ft.Container(height=20),

                section_title(
                    "My Learning Resources",
                    "Manage your submitted academic materials.",
                ),

                ft.Container(height=15),

                note_card(
                    "Python Programming Reviewer",
                    "Programming",
                    "Python Basics",
                    "BSCS",
                    "1st Year",
                    status="Approved",
                    points=10,
                ),

                note_card(
                    "Data Structures Notes",
                    "Data Structures",
                    "Linked Lists",
                    "BSCS",
                    "1st Year",
                    status="Pending",
                    points=15,
                ),

                note_card(
                    "Database Reviewer",
                    "Database",
                    "SQL",
                    "BSCS",
                    "2nd Year",
                    status="Approved",
                    points=15,
                ),
            ],
            spacing=12,
        )

    # ==========================================
    # SAVED NOTES
    # ==========================================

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

    # ==========================================
    # LEARN POINTS AND PREMIUM FEATURES
    # ==========================================

    def learn_points():
        balance_text = ft.Text(
            f"{learn_point_balance} Learn Points",
            size=25,
            weight=ft.FontWeight.BOLD,
            color="#9A7300",
        )

        redemption_message = ft.Text("", size=12)

        def unlock_feature(cost, feature_name, button):
            nonlocal learn_point_balance

            if button.disabled:
                return

            if learn_point_balance >= cost:
                learn_point_balance -= cost

                balance_text.value = (
                    f"{learn_point_balance} Learn Points"
                )

                button.text = "Unlocked (Demo)"
                button.disabled = True

                redemption_message.value = (
                    f"{feature_name} is marked as unlocked for this UI demonstration. "
                    "A real redemption process requires backend integration."
                )

                redemption_message.color = ft.Colors.GREEN_700

            else:
                redemption_message.value = (
                    "You do not have enough Learn Points for this feature."
                )

                redemption_message.color = ft.Colors.RED_400

            page.update()

        def premium_card(name, description, cost, icon):
            unlock_button = ft.ElevatedButton(
                f"Unlock for {cost} points",
                icon=ft.Icons.LOCK_OPEN,
                on_click=lambda e: unlock_feature(
                    cost,
                    name,
                    unlock_button,
                ),
                style=ft.ButtonStyle(
                    bgcolor=BLUE,
                    color=ft.Colors.WHITE,
                ),
            )

            return ft.Container(
                expand=True,
                padding=18,
                bgcolor=ft.Colors.WHITE,
                border=ft.Border.all(1, "#E1E7ED"),
                border_radius=12,
                content=ft.Column(
                    controls=[
                        ft.Icon(
                            icon,
                            size=30,
                            color=BLUE,
                        ),

                        ft.Text(
                            name,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                        ),

                        ft.Text(
                            description,
                            size=12,
                            color="#71808A",
                        ),

                        ft.Text(
                            f"{cost} Learn Points",
                            color="#9A7300",
                            weight=ft.FontWeight.BOLD,
                        ),

                        unlock_button,
                    ],
                    spacing=8,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            )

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
                                    balance_text,

                                    ft.Text(
                                        "Earn points through useful academic contributions approved for sharing.",
                                        size=13,
                                        color="#806A2B",
                                    ),
                                ],
                                spacing=4,
                            ),
                        ],
                        spacing=15,
                    ),
                ),

                ft.Container(height=25),

                section_title(
                    "Contribution History",
                    "Sample Learn Points activity.",
                ),

                ft.ListTile(
                    leading=ft.Icon(
                        ft.Icons.ADD_CIRCLE_OUTLINE,
                        color=ft.Colors.GREEN_600,
                    ),
                    title=ft.Text("Python Programming Reviewer"),
                    subtitle=ft.Text("Approved contribution"),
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
                    title=ft.Text("Database Management Notes"),
                    subtitle=ft.Text("Approved contribution"),
                    trailing=ft.Text(
                        "+15",
                        color=ft.Colors.GREEN_700,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),

                ft.Container(height=15),

                section_title(
                    "Premium Feature Redemption",
                    "Use Learn Points to unlock selected in-platform features.",
                ),

                ft.Row(
                    controls=[
                        premium_card(
                            "Enhanced Resource Filters",
                            "Access additional filters when browsing learning resources.",
                            50,
                            ft.Icons.FILTER_ALT,
                        ),

                        premium_card(
                            "Expanded Saved Resources",
                            "Increase the number of resources you can save.",
                            75,
                            ft.Icons.BOOKMARK_ADDED,
                        ),
                    ],
                    spacing=12,
                ),

                ft.Row(
                    controls=[
                        premium_card(
                            "Study Organization Tools",
                            "Access additional tools for organizing study materials.",
                            100,
                            ft.Icons.AUTO_AWESOME,
                        ),
                    ],
                    spacing=12,
                ),

                redemption_message,
            ],
            spacing=8,
        )

    # ==========================================
    # NOTE ACCURACY EVALUATION
    # ==========================================

    def note_accuracy_evaluation():
        selected_resource = ft.Dropdown(
            label="Select a learning resource",
            width=500,
            options=[
                ft.dropdown.Option("Python Programming Reviewer"),
                ft.dropdown.Option("Database Management Notes"),
                ft.dropdown.Option("Computer Networks Reviewer"),
            ],
        )

        result = ft.Column(spacing=8)

        message = ft.Text(
            "This screen is a front-end preview. Actual evaluation requires the system's evaluation process and trusted reference materials.",
            size=12,
            color="#71808A",
            italic=True,
        )

        def evaluate(e):
            result.controls.clear()

            if not selected_resource.value:
                result.controls.append(
                    ft.Text(
                        "Please select a learning resource first.",
                        color=ft.Colors.RED_400,
                    )
                )

            else:
                result.controls.extend([
                    ft.Text(
                        "Evaluation Preview",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=BLUE,
                    ),

                    ft.Text(
                        f"Selected Resource: {selected_resource.value}"
                    ),

                    ft.Text(
                        "Evaluation criteria preview:",
                        weight=ft.FontWeight.BOLD,
                    ),

                    ft.Checkbox(
                        label="Relevance to the stated topic",
                        value=True,
                        disabled=True,
                    ),

                    ft.Checkbox(
                        label="Clarity and organization of information",
                        value=True,
                        disabled=True,
                    ),

                    ft.Checkbox(
                        label="Completeness of the presented concepts",
                        value=False,
                        disabled=True,
                    ),

                    ft.Checkbox(
                        label="Consistency with trusted reference materials",
                        value=False,
                        disabled=True,
                    ),

                    ft.Container(
                        padding=15,
                        bgcolor="#FFF8D8",
                        border_radius=10,
                        content=ft.Column([
                            ft.Text(
                                "Sample Assessment: For Review",
                                weight=ft.FontWeight.BOLD,
                                color="#9A7300",
                            ),

                            ft.Text(
                                "No actual accuracy score is calculated in this front-end preview. "
                                "The final evaluation must be based on the implemented criteria and reference materials."
                            ),
                        ]),
                    ),
                ])

            page.update()

        return ft.Column(
            controls=[
                top_bar("Note Accuracy Evaluation"),

                ft.Container(height=20),

                section_title(
                    "Note Accuracy Evaluation and Comparison",
                    "Review the quality and accuracy of learning resources using the system's evaluation criteria.",
                ),

                ft.Container(height=15),

                ft.Text(
                    "This module is separate from Browse Notes. Browse Notes presents resources by search relevance; "
                    "this module is intended to assess note quality and accuracy.",
                    size=13,
                ),

                selected_resource,

                ft.ElevatedButton(
                    "Preview Evaluation",
                    icon=ft.Icons.FACT_CHECK,
                    on_click=evaluate,
                    style=ft.ButtonStyle(
                        bgcolor=BLUE,
                        color=ft.Colors.WHITE,
                    ),
                ),

                result,

                ft.Divider(),

                message,
            ],
            spacing=12,
        )

    # ==========================================
    # PROFILE
    # ==========================================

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
                                    "S",
                                    size=25,
                                    color=ft.Colors.WHITE,
                                ),
                            ),

                            ft.Text(
                                "Student User",
                                size=22,
                                weight=ft.FontWeight.BOLD,
                            ),

                            ft.Text(
                                "student@cspc.edu.ph",
                                color="#71808A",
                            ),

                            ft.Divider(),

                            ft.ListTile(
                                leading=ft.Icon(ft.Icons.SCHOOL),
                                title=ft.Text("Course"),
                                subtitle=ft.Text("BS Computer Science"),
                            ),

                            ft.ListTile(
                                leading=ft.Icon(ft.Icons.NUMBERS),
                                title=ft.Text("Year Level"),
                                subtitle=ft.Text("1st Year"),
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            ],
            spacing=10,
        )

    # ==========================================
    # PAGE RENDERING
    # ==========================================

    def render_page():
        main_area.controls.clear()

        pages = {
            "dashboard": dashboard,
            "browse": browse_notes,
            "upload": upload_note,
            "my_notes": my_notes,
            "saved": saved_notes,
            "points": learn_points,
            "accuracy": note_accuracy_evaluation,
            "profile": profile,
        }

        main_area.controls.append(
            pages.get(current_page, dashboard)()
        )

        page.update()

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
