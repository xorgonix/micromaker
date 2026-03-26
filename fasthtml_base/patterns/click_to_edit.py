"""
Click to Edit Pattern for FastHTML Boilerplate
Demonstrates inline editing of data objects without page refresh
"""

from fasthtml.common import Button, Div, Form, Input, Label, P, Strong
from typing import NamedTuple

# Example Contact model with click-to-edit functionality
class Contact(NamedTuple):
    name: str
    email: str

    def render_display(self, edit_url: str, **kwargs):
        """Render the display view with edit button"""
        return Div(hx_target="this", hx_swap="outerHTML", cls="card bg-base-100 shadow p-4")(
            Div(P(Strong("Name:"), f" {self.name}", cls="mb-2")),
            Div(P(Strong("Email:"), f" {self.email}", cls="mb-4")),
            Button("Edit", hx_get=edit_url, cls="btn btn-primary btn-sm", **kwargs)
        )

    def render_edit_form(self, put_url: str, cancel_url: str, **kwargs):
        """Render the edit form"""
        return Form(
            hx_put=put_url,
            hx_target="this",
            hx_swap="outerHTML",
            cls="card bg-base-100 shadow p-4",
            **kwargs
        )(
            Div(cls="form-control mb-4")(
                Label("Name", cls="label"),
                Input(type="text", name="name", value=self.name, cls="input input-bordered w-full", required=True)
            ),
            Div(cls="form-control mb-4")(
                Label("Email", cls="label"),
                Input(type="email", name="email", value=self.email, cls="input input-bordered w-full", required=True)
            ),
            Div(
                Button("Save", type="submit", cls="btn btn-primary mr-2"),
                Button("Cancel", hx_get=cancel_url, cls="btn btn-ghost"),
                cls="flex gap-2"
            )
        )

# Example usage functions
def get_contact_display(contact: Contact, contact_id: int):
    """Get the display view for a contact"""
    return contact.render_display(f"/contact/{contact_id}/edit")

def get_contact_edit_form(contact: Contact, contact_id: int):
    """Get the edit form for a contact"""
    return contact.render_edit_form(f"/contact/{contact_id}", f"/contact/{contact_id}")

def update_contact(contact_id: int, name: str, email: str):
    """Update contact and return display view"""
    updated_contact = Contact(name=name, email=email)
    # Here you would save to database
    return get_contact_display(updated_contact, contact_id)

# Generic click-to-edit for any namedtuple
def render_click_to_edit_display(item: NamedTuple, edit_url: str, **kwargs):
    """Generic display renderer for any NamedTuple"""
    content = []
    for field_name, field_value in item._asdict().items():
        content.append(Div(P(Strong(f"{field_name.title()}:"), f" {field_value}")))

    content.append(Button("Edit", hx_get=edit_url, cls="btn btn-primary btn-sm", **kwargs))
    return Div(hx_target="this", hx_swap="outerHTML", cls="click-to-edit-display")(*content)

def render_click_to_edit_form(item: NamedTuple, put_url: str, cancel_url: str, **kwargs):
    """Generic edit form renderer for any NamedTuple"""
    form_fields = []
    for field_name, field_value in item._asdict().items():
        field_type = "email" if "email" in field_name.lower() else "text"
        form_fields.append(Div(
            Label(field_name.title(), cls="label"),
            Input(
                type=field_type,
                name=field_name,
                value=str(field_value),
                cls="input input-bordered w-full",
                required=True
            ),
            cls="form-control"
        ))

    form_fields.append(Div(
        Button("Save", type="submit", cls="btn btn-primary"),
        Button("Cancel", hx_get=cancel_url, cls="btn btn-ghost"),
        cls="flex gap-2 mt-4"
    ))

    return Form(
        hx_put=put_url,
        hx_target="this",
        hx_swap="outerHTML",
        cls="click-to-edit-form",
        **kwargs
    )(*form_fields)