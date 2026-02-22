import frappe

def book_permission_query(user, doctype=None):
    if user == "Administrator":
        return ""
    member = frappe.db.get_value("Library Member", {"email": user}, "name")

    if not member:
        return "1=0"
    return f"`tabLibrary Transaction`.member = {frappe.db.escape(member)}"