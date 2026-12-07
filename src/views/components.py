"""Small reusable widgets. Colors come from the theme so light and dark mode both stay readable."""

import logging
from pathlib import Path

import flet as ft

from data.models import Note

log = logging.getLogger(__name__)

BLUE = "#1455A0"
YELLOW = "#FFD740"

STATUS_COLORS = {
    "Approved": ft.Colors.GREEN_700,
    "Pending": ft.Colors.ORANGE_700,
    "Draft": ft.Colors.BLUE_GREY_500,
    "Rejected": ft.Colors.RED_600,
    "Archived": ft.Colors.BROWN_400,
}


def card(content: ft.Control, padding: int = 16, **kwargs) -> ft.Container:
    """A bordered surface that adapts to the theme."""
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border_radius=12,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        **kwargs,
    )


def page_header(title: str, subtitle: str = "") -> ft.Column:
    """Section heading with an optional muted subtitle."""
    controls = [ft.Text(title, size=22, weight=ft.FontWeight.BOLD)]
    if subtitle:
        controls.append(ft.Text(subtitle, size=13, color=ft.Colors.ON_SURFACE_VARIANT))
    return ft.Column(controls, spacing=2)


def muted(text: str, size: int = 12) -> ft.Text:
    """Secondary text."""
    return ft.Text(text, size=size, color=ft.Colors.ON_SURFACE_VARIANT)


def stat_card(title: str, value: str, icon: str, caption: str = "") -> ft.Container:
    """A metric tile that takes a full row on phones and a third of the row on desktops."""
    body = ft.Row(
        [
            ft.Icon(icon, color=ft.Colors.PRIMARY, size=28),
            ft.Column(
                [
                    ft.Text(value, size=24, weight=ft.FontWeight.BOLD),
                    ft.Text(title, weight=ft.FontWeight.BOLD, size=13),
                    muted(caption),
                ],
                spacing=1,
            ),
        ],
        spacing=14,
    )
    return card(body, col={"xs": 12, "sm": 4})


def status_label(status: str) -> ft.Text:
    """Colored status text."""
    return ft.Text(
        status,
        size=11,
        weight=ft.FontWeight.BOLD,
        color=STATUS_COLORS.get(status, ft.Colors.ON_SURFACE_VARIANT),
    )


def empty_state(message: str) -> ft.Container:
    """Friendly placeholder for an empty list."""
    return card(
        ft.Row([ft.Icon(ft.Icons.INBOX_OUTLINED), muted(message, 13)], spacing=10),
    )


def note_tile(
    note: Note,
    actions: list[ft.Control] | None = None,
    badge: str = "",
    show_owner: bool = False,
    on_open=None,
    matched_terms: tuple[str, ...] = (),
) -> ft.Container:
    """One note in a list. ``actions`` are buttons placed under the text so they wrap on phones."""
    details = f"{note.subject} • {note.topic}  |  {note.course} • {note.level}"
    if show_owner:
        details += f"  |  by {note.owner_name}"
    header = [ft.Text(note.title, size=16, weight=ft.FontWeight.BOLD, expand=True)]
    header.append(status_label(note.status))
    lines: list[ft.Control] = [ft.Row(header), muted(details, 12)]
    if badge:
        lines.append(
            ft.Row(
                [
                    ft.Icon(ft.Icons.AUTO_AWESOME, size=14, color=ft.Colors.AMBER_700),
                    ft.Text(badge, size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_800),
                ],
                spacing=4,
            )
        )
    if matched_terms:
        lines.append(muted(f"Matched terms: {', '.join(matched_terms)}"))
    if note.keywords:
        lines.append(muted(f"Keywords: {note.keywords}"))
    if note.points_awarded:
        lines.append(
            ft.Text(f"+{note.points_awarded} Learn Points", size=12, color=ft.Colors.AMBER_800)
        )
    if note.file_name:
        lines.append(muted(f"Attachment: {note.file_name}"))
    if note.status == "Rejected" and note.reviewer_comment:
        lines.append(
            ft.Text(f"Reviewer: {note.reviewer_comment}", size=12, color=ft.Colors.RED_400)
        )
    if actions:
        lines.append(ft.Row(actions, wrap=True, spacing=8, run_spacing=4))
    return ft.Container(
        content=ft.Column(lines, spacing=5),
        padding=16,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border_radius=12,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        on_click=on_open,
    )


def bar_row(label: str, value: int, maximum: int, label_width: int = 130) -> ft.Row:
    """A labelled horizontal bar (a lightweight chart that works at any width)."""
    fraction = value / maximum if maximum else 0
    return ft.Row(
        [
            ft.Text(
                label, size=12, width=label_width, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS
            ),
            ft.ProgressBar(value=fraction, expand=True, color=ft.Colors.PRIMARY, height=10),
            ft.Text(str(value), size=12, width=28, text_align=ft.TextAlign.END),
        ],
        spacing=8,
    )


def count_table(columns: tuple[str, str], rows: list[tuple[str, int]]) -> ft.DataTable:
    """A two-column DataTable of computed values."""
    return ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text(columns[0])),
            ft.DataColumn(ft.Text(columns[1]), numeric=True),
        ],
        rows=[
            ft.DataRow(cells=[ft.DataCell(ft.Text(name)), ft.DataCell(ft.Text(str(count)))])
            for name, count in rows
        ],
    )


def confirm_dialog(ctx, title: str, message: str, confirm_label: str, on_confirm) -> None:
    """Ask before a destructive step."""

    def close(_e=None):
        ctx.page.pop_dialog()

    def confirmed(_e):
        close()
        on_confirm()

    ctx.page.show_dialog(
        ft.AlertDialog(
            modal=True,
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[
                ft.TextButton("Cancel", on_click=close),
                ft.ElevatedButton(confirm_label, on_click=confirmed),
            ],
        )
    )


def show_note_dialog(ctx, note: Note) -> None:
    """Read a note in a dialog. Approved notes (and your own) can be copied, saved or shared."""
    body = note.content or note.description or "(No text was added to this note.)"
    user = ctx.vm.store.current_user
    can_share = note.status == "Approved" or (user is not None and note.owner_id == user.id)

    async def open_file(_event) -> None:
        try:
            await ft.UrlLauncher().launch_url(Path(note.file_path).as_uri())
        except Exception:
            log.exception("Could not open the attached file")
            ctx.toast(f"Could not open the file. It is stored at: {note.file_path}", True)

    async def copy_text(_event) -> None:
        result = ctx.vm.notes.export_text(note.id)
        if not result.ok:
            ctx.show_result(result)
            return
        try:
            await ft.Clipboard().set(result.data)
            ctx.toast("Note copied to the clipboard.")
        except Exception:
            log.exception("Could not copy to the clipboard")
            ctx.toast("The clipboard is not available here.", True)

    async def save_text(_event) -> None:
        try:
            name = "".join(c if c.isalnum() else "_" for c in note.title)[:60] or "note"
            path = await ft.FilePicker().save_file(
                dialog_title="Save a shareable copy of this note",
                file_name=f"{name}.txt",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["txt"],
            )
            if path:
                ctx.show_result(ctx.vm.notes.save_export(note.id, path))
        except Exception:
            log.exception("Could not save the note")
            ctx.toast("Saving a file works in the desktop app.", True)

    async def share_text(_event) -> None:
        result = ctx.vm.notes.export_text(note.id)
        if not result.ok:
            ctx.show_result(result)
            return
        try:
            await ft.Share().share_text(result.data, title=note.title)
        except Exception:
            log.exception("Could not open the share sheet")
            ctx.toast("Sharing is not available here. Use Copy or Save instead.", True)

    details: list[ft.Control] = [
        muted(f"{note.subject} • {note.topic} • {note.course} • {note.level}", 12),
        muted(f"by {note.owner_name}", 12),
    ]
    if note.keywords:
        details.append(muted(f"Keywords: {note.keywords}", 12))
    content: list[ft.Control] = [*details, ft.Text(body, selectable=True)]
    related = ctx.vm.notes.related_notes(note.id) if note.status == "Approved" else []
    if related:
        content += [
            ft.Divider(),
            ft.Text("Related notes", weight=ft.FontWeight.BOLD),
            *[
                muted(f"{h.note.title}  ({h.percent}% similar; {', '.join(h.terms)})", 12)
                for h in related
            ],
        ]
    share_buttons: list[ft.Control] = (
        [
            ft.OutlinedButton("Copy", icon=ft.Icons.COPY, on_click=copy_text),
            ft.OutlinedButton("Save as file", icon=ft.Icons.FILE_DOWNLOAD, on_click=save_text),
            ft.OutlinedButton("Share", icon=ft.Icons.SHARE, on_click=share_text),
        ]
        if can_share
        else []
    )
    ctx.page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(note.title),
            content=ft.Container(
                width=520,
                content=ft.Column(content, scroll=ft.ScrollMode.AUTO, tight=True),
            ),
            actions=[
                *share_buttons,
                *(
                    [ft.OutlinedButton("Open file", icon=ft.Icons.OPEN_IN_NEW, on_click=open_file)]
                    if note.file_path
                    else []
                ),
                ft.TextButton("Close", on_click=lambda _e: ctx.page.pop_dialog()),
            ],
        )
    )
