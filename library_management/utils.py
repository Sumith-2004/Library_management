import frappe

def book_permission_query(user, doctype=None):
    if user == "Administrator":
        return ""
    if "Library Staff" in frappe.get_roles(user):
        return ""  
    member = frappe.db.get_value("Library Member", {"email": user}, "name")

    if member:
        return f"`tabLibrary Transaction`.member = {frappe.db.escape(member)}"
    return "1=0"