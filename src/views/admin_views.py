"""Administrator screens: dashboard, submissions, users, references, activity."""

import logging

import flet as ft

from data.models import Note
from services.review import ReviewReport
from viewmodels.workflow import NoteStatus, allowed_targets
from views.base import BaseView
from views.components import (
    bar_row,
    card,
    confirm_dialog,
    count_table,
    empty_state,
    muted,
    note_tile,
    page_header,
    show_note_dialog,
    stat_card,
)

log = logging.getLogger(__name__)

FILTERS = ("Pending", "Approved", "Rejected", "Archived", "All")


class AdminDashboard(BaseView):
    """Platform-wide numbers."""

    topics = ("notes", "users", "points")

    def __init__(self, ctx):
        super().__init__(ctx)
        self.refresh()

    def refresh(self) -> None:
        s = self.ctx.vm.summary.admin()
        top = max((n for _, n in s.approved_by_subject), default=0)
        self.root.controls = [
            page_header(
                "Admin Dashboard", "Monitor users, resources and submitted academic content."
            ),
            ft.ResponsiveRow(
                [
                    stat_card(
                        "Students", str(s.students), ft.Icons.PEOPLE_OUTLINE, "Registered accounts"
                    ),
                    stat_card(
                        "Resources", str(s.notes), ft.Icons.DESCRIPTION_OUTLINED, "All notes"
                    ),
                    stat_card(
                        "Pending", str(s.pending), ft.Icons.PENDING_ACTIONS, "Awaiting review"
                    ),
                ],
                run_spacing=12,
            ),
            page_header("Notes by status"),
            count_table(("Status", "Notes"), list(s.by_status.items())),
            page_header("Approved resources by subject"),
            *(
                [bar_row(n, c, top) for n, c in s.approved_by_subject]
                or [empty_state("No approved notes yet.")]
            ),
            page_header("Top contributors", "Learn Points earned"),
            *(
                [count_table(("Student", "Points"), s.top_contributors)]
                if s.top_contributors
                else [empty_state("No points have been earned yet.")]
            ),
            page_header(
                "Academic notes dataset",
                "Notes with subject, topic, course level and keywords (CSV).",
            ),
            ft.Row(
                [
                    ft.OutlinedButton(
                        "Load synthetic demo data",
                        icon=ft.Icons.SCIENCE_OUTLINED,
                        on_click=self.ctx.guard(
                            lambda _e: self.ctx.show_result(self.ctx.vm.moderation.load_demo_data())
                        ),
                    ),
                    ft.OutlinedButton(
                        "Import dataset (CSV)",
                        icon=ft.Icons.FILE_UPLOAD,
                        on_click=self.import_dataset,
                    ),
                    ft.OutlinedButton(
                        "Export dataset (CSV)",
                        icon=ft.Icons.FILE_DOWNLOAD,
                        on_click=self.export_dataset,
                    ),
                ],
                wrap=True,
            ),
        ]

    async def import_dataset(self, _event) -> None:
        """Pick a CSV file and add its notes as approved resources."""
        try:
            picked = await ft.FilePicker().pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["csv"],
            )
            if not picked:
                return
            if not picked[0].path:
                self.ctx.toast("Importing files works in the desktop app.", True)
                return
            self.ctx.busy(True)
            try:
                result = self.ctx.vm.moderation.import_dataset(picked[0].path)
            finally:
                self.ctx.busy(False)
            self.ctx.show_result(result)
        except Exception:
            log.exception("Dataset import failed")
            self.ctx.toast("The dataset could not be imported.", True)

    async def export_dataset(self, _event) -> None:
        """Save every approved note and its metadata to a CSV file."""
        try:
            path = await ft.FilePicker().save_file(
                dialog_title="Export the approved notes dataset",
                file_name="learn2earn_dataset.csv",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["csv"],
            )
            if path:
                self.ctx.show_result(self.ctx.vm.moderation.export_dataset(path))
        except Exception:
            log.exception("Dataset export failed")
            self.ctx.toast("Saving a file works in the desktop app.", True)


class SubmissionsView(BaseView):
    """Review queue with approve, reject, archive and restore."""

    topics = ("notes",)

    def __init__(self, ctx):
        super().__init__(ctx)
        self.current = "Pending"
        self.filter_row = ft.Row(wrap=True, spacing=6)
        self.list = ft.Column(spacing=10)
        self.root.controls = [
            page_header("Resource Submissions", "Review submitted learning resources."),
            self.filter_row,
            self.list,
        ]
        self.refresh()

    def refresh(self) -> None:
        self.filter_row.controls = [
            (ft.ElevatedButton if name == self.current else ft.OutlinedButton)(
                name, on_click=self.ctx.guard(lambda _e, n=name: self._select(n))
            )
            for name in FILTERS
        ]
        status = None if self.current == "All" else self.current
        notes = self.ctx.vm.moderation.submissions(status)
        self.list.controls = [
            note_tile(n, actions=self._actions(n), show_owner=True) for n in notes
        ] or [empty_state(f"No {self.current.lower()} notes.")]

    def _select(self, name: str) -> None:
        self.current = name
        self.refresh()
        self.ctx.page.update()

    def _actions(self, note: Note) -> list[ft.Control]:
        ctx = self.ctx
        actions: list[ft.Control] = [
            ft.TextButton(
                "Read",
                icon=ft.Icons.MENU_BOOK,
                on_click=lambda _e, n=note: show_note_dialog(ctx, n),
            ),
        ]
        if note.status == "Pending":
            actions.append(
                ft.TextButton(
                    "Review report",
                    icon=ft.Icons.FACT_CHECK,
                    on_click=ctx.guard(lambda _e, n=note: self._report(n)),
                )
            )
        for target in allowed_targets(note.status, "admin"):
            if target is NoteStatus.REJECTED:
                actions.append(
                    ft.OutlinedButton(
                        "Reject",
                        icon=ft.Icons.CLOSE,
                        on_click=lambda _e, n=note: self._reject_dialog(n),
                    )
                )
            else:
                label = {
                    "Approved": "Approve" if note.status == "Pending" else "Restore",
                    "Archived": "Archive",
                }[target.value]
                actions.append(
                    ft.ElevatedButton(
                        label,
                        icon=ft.Icons.CHECK
                        if target is NoteStatus.APPROVED
                        else ft.Icons.ARCHIVE_OUTLINED,
                        on_click=ctx.guard(
                            lambda _e, n=note, t=target: ctx.show_result(
                                ctx.vm.moderation.change_status(n.id, t), undo=True
                            )
                        ),
                    )
                )
        return actions

    def _report(self, note: Note) -> None:
        """Show relevance, originality and quality for the reviewer (nothing is changed)."""
        self.ctx.busy(True)
        try:
            report: ReviewReport | None = self.ctx.vm.moderation.review_report(note.id)
        finally:
            self.ctx.busy(False)
        if report is None:
            return

        def score_row(name: str, value: float | None) -> ft.Control:
            if value is None:
                return ft.Row([muted(name), muted("not scored")])
            return bar_row(name, int(value), 100, label_width=150)

        original = report.originality_result
        lines: list[ft.Control] = [
            ft.Text(report.suggestion, weight=ft.FontWeight.BOLD),
            score_row("Relevance", report.relevance),
            score_row("Originality", report.originality),
            score_row("Quality", report.quality),
            muted(
                f"Overall accuracy {report.accuracy.score:.0f}/100 ({report.accuracy.label}). "
                f"Originality: {original.label}."
            ),
            *[muted(f"• {c}") for c in report.concerns],
            muted(
                "These scores are an aid. They compare wording and structure and cannot prove "
                "that the content is correct or that re-worded text was not copied."
            ),
        ]
        self.ctx.page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(f"Review report: {note.title}"),
                content=ft.Container(
                    width=460,
                    content=ft.Column(lines, tight=True, scroll=ft.ScrollMode.AUTO, spacing=8),
                ),
                actions=[ft.TextButton("Close", on_click=lambda _e: self.ctx.page.pop_dialog())],
            )
        )

    def _reject_dialog(self, note: Note) -> None:
        reason = ft.TextField(
            label="Reason for rejection", multiline=True, min_lines=2, max_lines=4
        )

        def confirm(_e) -> None:
            result = self.ctx.vm.moderation.change_status(
                note.id, NoteStatus.REJECTED, reason.value or ""
            )
            if result.ok:
                self.ctx.page.pop_dialog()
                self.ctx.show_result(result, undo=True)
            else:
                reason.error_text = result.errors.get("comment")
                self.ctx.page.update()

        self.ctx.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(f"Reject '{note.title}'"),
                content=ft.Container(width=420, content=reason),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda _e: self.ctx.page.pop_dialog()),
                    ft.ElevatedButton("Reject note", on_click=self.ctx.guard(confirm)),
                ],
            )
        )


class UsersView(BaseView):
    """Search, disable and delete student accounts."""

    topics = ("users",)

    def __init__(self, ctx):
        super().__init__(ctx)
        self.search = ft.TextField(
            hint_text="Search users...",
            prefix_icon=ft.Icons.SEARCH,
            on_change=ctx.guard(lambda _e: self._update()),
        )
        self.list = ft.Column(spacing=10)
        self.root.controls = [
            page_header("Users", "Manage Learn2Earn student accounts."),
            self.search,
            self.list,
        ]
        self.refresh()

    def _update(self) -> None:
        self.refresh()
        self.ctx.page.update()

    def refresh(self) -> None:
        users = self.ctx.vm.moderation.users(self.search.value)
        self.list.controls = [self._row(u) for u in users] or [empty_state("No matching students.")]

    def _row(self, user) -> ft.Container:
        ctx = self.ctx
        status = "Active" if user.is_active else "Disabled"
        return card(
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text(user.full_name, weight=ft.FontWeight.BOLD, expand=True),
                            muted(status),
                        ]
                    ),
                    muted(f"{user.email}  |  {user.course} • {user.year_level}"),
                    ft.Row(
                        [
                            ft.OutlinedButton(
                                "Disable" if user.is_active else "Enable",
                                on_click=ctx.guard(
                                    lambda _e, u=user: ctx.show_result(
                                        ctx.vm.moderation.set_user_active(u.id, not u.is_active)
                                    )
                                ),
                            ),
                            ft.TextButton(
                                "Delete",
                                icon=ft.Icons.DELETE_OUTLINE,
                                on_click=lambda _e, u=user: confirm_dialog(
                                    ctx,
                                    "Delete account?",
                                    f"{u.full_name} and all of their notes and points will be permanently deleted.",
                                    "Delete",
                                    ctx.guard(
                                        lambda: ctx.show_result(ctx.vm.moderation.delete_user(u.id))
                                    ),
                                ),
                            ),
                        ],
                        wrap=True,
                    ),
                ],
                spacing=4,
            )
        )


class ReferencesView(BaseView):
    """Trusted reference texts used by the accuracy evaluation."""

    topics = ("notes",)

    def __init__(self, ctx):
        super().__init__(ctx)
        self.subject = ft.TextField(label="Subject (must match the notes' subject)")
        self.title = ft.TextField(label="Reference title")
        self.body = ft.TextField(label="Reference text", multiline=True, min_lines=4, max_lines=10)
        self.list = ft.Column(spacing=10)
        self.root.controls = [
            page_header(
                "Trusted References", "Notes are compared with these texts during evaluation."
            ),
            self.subject,
            self.title,
            self.body,
            ft.ElevatedButton("Add reference", icon=ft.Icons.ADD, on_click=ctx.guard(self.add)),
            self.list,
        ]
        self.refresh()

    def add(self, _event=None) -> None:
        """Validate and add the reference."""
        result = self.ctx.vm.moderation.add_reference(
            self.subject.value or "", self.title.value or "", self.body.value or ""
        )
        self.subject.error_text = result.errors.get("subject")
        self.title.error_text = result.errors.get("title")
        self.body.error_text = result.errors.get("body")
        if result.ok:
            self.subject.value = self.title.value = self.body.value = ""
        self.ctx.page.update()
        self.ctx.show_result(result)

    def refresh(self) -> None:
        self.list.controls = [
            card(
                ft.Row(
                    [
                        ft.Column(
                            [ft.Text(r.title, weight=ft.FontWeight.BOLD), muted(r.subject)],
                            expand=True,
                            spacing=2,
                        ),
                        ft.IconButton(
                            ft.Icons.DELETE_OUTLINE,
                            tooltip="Remove reference",
                            on_click=self.ctx.guard(
                                lambda _e, i=r.id: self.ctx.show_result(
                                    self.ctx.vm.moderation.delete_reference(i)
                                )
                            ),
                        ),
                    ]
                )
            )
            for r in self.ctx.vm.moderation.references()
        ] or [empty_state("No references yet. Add one so accuracy scores can check consistency.")]


class ActivityView(BaseView):
    """Recent platform activity."""

    topics = ("notes", "users", "points")

    def __init__(self, ctx):
        super().__init__(ctx)
        self.refresh()

    def refresh(self) -> None:
        self.root.controls = [
            page_header("Activity", "Recent activity within the platform."),
            *(
                [
                    card(
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.HISTORY, color=ft.Colors.PRIMARY),
                                ft.Column(
                                    [
                                        ft.Text(a.action, weight=ft.FontWeight.BOLD),
                                        muted(f"{a.actor_name}: {a.detail}"),
                                    ],
                                    expand=True,
                                    spacing=2,
                                ),
                                muted(a.created_at),
                            ]
                        )
                    )
                    for a in self.ctx.vm.moderation.activity()
                ]
                or [empty_state("No activity yet.")]
            ),
        ]
