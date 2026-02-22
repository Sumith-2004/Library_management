# Copyright (c) 2026, Sumith and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Book(Document):
	def before_save(self):
		self.handle_add_books()
		self.calculate_currently_issued()
		self.validate_available_books()
		self.update_status()

	def handle_add_books(self):
		if self.add_copies and self.add_copies > 0:
			if not self.total_copies :
				self.total_copies = 0
			if not self.available_copies :
				self.available_copies =0

			self.total_copies += self.add_copies
			self.available_copies += self.add_copies

			self.add_copies = 0

	def calculate_currently_issued(self):
		if self.total_copies and self.available_copies:
			self.issued_copies = self.total_copies - self.available_copies
		else:
			self.issued_copies = 0
	
	def validate_available_books(self):
		if self.available_copies and self.available_copies < 0:
			frappe.throw(
                f"Available books cannot be negative! Current value: {self.available_books}"
            )

	def update_status(self):
		if self.available_copies == 0:
			self.status = "Out of Stock"
		else:
			self.status = "Available"