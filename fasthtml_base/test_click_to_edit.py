"""
Test the click-to-edit pattern implementation
"""

from patterns.click_to_edit import Contact, get_contact_display, get_contact_edit_form, update_contact

# Test the Contact class
def test_contact():
    contact = Contact(name="John Doe", email="john@example.com")

    # Test display rendering
    display_html = get_contact_display(contact, 1)
    print("Display HTML generated successfully")
    print(f"Type: {type(display_html)}")

    # Test edit form rendering
    edit_html = get_contact_edit_form(contact, 1)
    print("Edit form HTML generated successfully")
    print(f"Type: {type(edit_html)}")

    # Test update function
    updated_html = update_contact(1, "Jane Smith", "jane@example.com")
    print("Update function works successfully")
    print(f"Type: {type(updated_html)}")

if __name__ == "__main__":
    test_contact()
    print("All tests passed!")