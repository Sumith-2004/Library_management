# Copyright (c) 2026, Sumith and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days, date_diff, getdate

class LibraryTransaction(Document):
	def validate(self):
		if self.issue_date:
			self.expected_return_date = add_days(self.issue_date, 14)
			self.days_overdue = 0
			self.penalty_amount = 0
		
		if self.expected_return_date and self.actual_return_date:
			overdue = date_diff(self.actual_return_date, self.expected_return_date)

			if overdue > 0:
				self.days_overdue = overdue
				self.penalty_amount = overdue * 10
				self.status = "Overdue"
			else:
				self.status = "Returned"
			
		if self.penalty_paid == 1:
			self.status = "Returned"
		
		self.validate_transaction()

	def validate_transaction(self):
		if self.transaction_type == "Issue":
			self.validate_issue()
		elif self.transaction_type == "Return":
			self.validate_return()

	def validate_return(self):
		"""
		Validate return transaction
		"""
		pass

	def validate_issue(self):
		book = frappe.get_doc("Book", self.book)
	
		if book.available_copies <= 0:
			frappe.throw(
				f"Sorry! '{book.book_name}' is currently not available. "
				f"All {book.total_copies} copies are issued."
			)
		

		member = frappe.get_doc("Library Member", self.member)
		
	
		if member.status != "Active":
			frappe.throw(f"Member {member.full_name} is not active!")

	
		if member.membership_end_date and member.membership_end_date < getdate():
			frappe.throw(f"Member {member.full_name}'s membership has expired!")

	
		issued_count = frappe.db.count("Library Transaction", {
			"member": self.member,
			"status": "Issued"
		})


		if issued_count >= member.max_books_allowed:
			frappe.throw(
				f"Member {member.full_name} has already issued {issued_count} books. "
				f"Maximum allowed is {member.max_books_allowed}."
			)

		already_issued = frappe.db.exists("Library Transaction", {
			"member": self.member,
			"book": self.book,
			"status": "Issued"
		})

	
		if already_issued and already_issued != self.name:
			frappe.throw(
				f"Book '{book.book_name}' is already issued to {member.full_name}!"
			)
	
	def after_insert(self):
		if self.transaction_type == "Issue":
			self.process_issue()
	
	def on_update(self):
		if self.has_value_changed("transaction_type"):
			old_type = self.get_doc_before_save().transaction_type if self.get_doc_before_save() else None
			
			if old_type == "Issue" and self.transaction_type == "Return":
				self.process_return()
	
	def process_issue(self):
		book = frappe.get_doc("Book", self.book)
		book.available_copies -= 1
		book.save()  
		
		
		self.db_set('status', 'Issued')
		
	
		frappe.msgprint(
			f"Book '{book.book_name}' issued successfully to {self.member_name}! "
			f"Available copies: {book.available_copies}",
			alert=True,
			indicator="green"
		)

	def process_return(self):
		book = frappe.get_doc("Book", self.book)
		book.available_copies += 1
		book.save()  

		if self.status == "Overdue":
			frappe.msgprint(
				f"Book returned {self.days_overdue} days late. "
				f"Fine: ₹{self.penalty_amount}. Please pay the fine.",
				alert=True,
				indicator="orange"
			)
		else:  # status is "Returned"
			frappe.msgprint(
				f"Book '{book.book_name}' returned on time!",
				alert=True,
				indicator="green"
			)