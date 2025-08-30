"""
Products management tab for the Sales Automation Platform
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging
from datetime import datetime

from models import Product

class ProductsTab:
    """Products management tab"""
    
    def __init__(self, parent, db_manager):
        self.parent = parent
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
        
        self.frame = ttk.Frame(parent)
        self.selected_product = None
        self.setup_ui()
        self.refresh_products()
    
    def setup_ui(self):
        """Setup the products tab UI"""
        # Main container with paned window
        paned = ttk.PanedWindow(self.frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Product list
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        # Search frame
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.on_search_change)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Products treeview
        columns = ("ID", "Name", "Price", "Stock", "Category", "Status")
        self.products_tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        self.products_tree.heading("ID", text="ID")
        self.products_tree.heading("Name", text="Product Name")
        self.products_tree.heading("Price", text="Price")
        self.products_tree.heading("Stock", text="Stock")
        self.products_tree.heading("Category", text="Category")
        self.products_tree.heading("Status", text="Status")
        
        self.products_tree.column("ID", width=50)
        self.products_tree.column("Name", width=200)
        self.products_tree.column("Price", width=80)
        self.products_tree.column("Stock", width=80)
        self.products_tree.column("Category", width=100)
        self.products_tree.column("Status", width=80)
        
        # Scrollbar for treeview
        tree_scroll = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.products_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind selection event
        self.products_tree.bind("<<TreeviewSelect>>", self.on_product_select)
        
        # Right panel - Product details
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=1)
        
        # Product form
        self.setup_product_form(right_frame)
        
        # Buttons frame
        buttons_frame = ttk.Frame(right_frame)
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(buttons_frame, text="New Product", command=self.new_product).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Save Product", command=self.save_product).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Delete Product", command=self.delete_product).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Refresh", command=self.refresh_products).pack(side=tk.RIGHT)
    
    def setup_product_form(self, parent):
        """Setup product form"""
        # Product details frame
        details_frame = ttk.LabelFrame(parent, text="Product Details")
        details_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Form fields
        ttk.Label(details_frame, text="Product Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.name_var, width=40).grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(details_frame, text="Description:").grid(row=1, column=0, sticky=tk.NW, padx=5, pady=5)
        self.description_text = tk.Text(details_frame, height=4, width=40)
        self.description_text.grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(details_frame, text="Price:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.price_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.price_var, width=20).grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(details_frame, text="Cost:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.cost_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.cost_var, width=20).grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(details_frame, text="Stock:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        self.stock_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.stock_var, width=20).grid(row=4, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(details_frame, text="Category:").grid(row=5, column=0, sticky=tk.W, padx=5, pady=5)
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(details_frame, textvariable=self.category_var, width=37)
        category_combo['values'] = ('Electronics', 'Accessories', 'Audio', 'Cables', 'Phone Cases', 'Car Accessories', 'Other')
        category_combo.grid(row=5, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(details_frame, text="Image URL:").grid(row=6, column=0, sticky=tk.W, padx=5, pady=5)
        image_frame = ttk.Frame(details_frame)
        image_frame.grid(row=6, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        self.image_url_var = tk.StringVar()
        ttk.Entry(image_frame, textvariable=self.image_url_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(image_frame, text="Browse", command=self.browse_image).pack(side=tk.RIGHT, padx=(5, 0))
        
        self.active_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(details_frame, text="Active", variable=self.active_var).grid(row=7, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Configure grid weights
        details_frame.columnconfigure(1, weight=1)
    
    def browse_image(self):
        """Browse for image file"""
        file_path = filedialog.askopenfilename(
            title="Select Product Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp"), ("All files", "*.*")]
        )
        if file_path:
            self.image_url_var.set(file_path)
    
    def refresh_products(self):
        """Refresh products list"""
        try:
            # Clear existing items
            for item in self.products_tree.get_children():
                self.products_tree.delete(item)
            
            # Get products from database
            products = self.db_manager.get_all_products()
            
            # Apply search filter
            search_term = self.search_var.get().lower()
            
            # Populate treeview
            for product in products:
                if not search_term or search_term in product.name.lower() or search_term in product.category.lower():
                    status = "Active" if product.active else "Inactive"
                    self.products_tree.insert("", tk.END, values=(
                        product.id,
                        product.name,
                        f"${product.price:.2f}",
                        product.stock,
                        product.category,
                        status
                    ), tags=(str(product.id),))
            
        except Exception as e:
            self.logger.error(f"Error refreshing products: {e}")
            messagebox.showerror("Error", f"Failed to refresh products: {e}")
    
    def on_search_change(self, *args):
        """Handle search input change"""
        self.refresh_products()
    
    def on_product_select(self, event):
        """Handle product selection"""
        selection = self.products_tree.selection()
        if selection:
            item = self.products_tree.item(selection[0])
            product_id = int(item['values'][0])
            self.load_product(product_id)
    
    def load_product(self, product_id):
        """Load product into form"""
        try:
            product = self.db_manager.get_product(product_id)
            if product:
                self.selected_product = product
                
                # Populate form fields
                self.name_var.set(product.name)
                self.description_text.delete('1.0', tk.END)
                self.description_text.insert('1.0', product.description)
                self.price_var.set(str(product.price))
                self.cost_var.set(str(product.cost))
                self.stock_var.set(str(product.stock))
                self.category_var.set(product.category)
                self.image_url_var.set(product.image_url)
                self.active_var.set(product.active)
        except Exception as e:
            self.logger.error(f"Error loading product: {e}")
            messagebox.showerror("Error", f"Failed to load product: {e}")
    
    def new_product(self):
        """Clear form for new product"""
        self.selected_product = None
        
        # Clear all fields
        self.name_var.set("")
        self.description_text.delete('1.0', tk.END)
        self.price_var.set("")
        self.cost_var.set("")
        self.stock_var.set("0")
        self.category_var.set("")
        self.image_url_var.set("")
        self.active_var.set(True)
    
    def save_product(self):
        """Save product"""
        try:
            # Validate fields
            name = self.name_var.get().strip()
            if not name:
                messagebox.showerror("Validation Error", "Product name is required")
                return
            
            try:
                price = float(self.price_var.get() or 0)
                cost = float(self.cost_var.get() or 0)
                stock = int(self.stock_var.get() or 0)
            except ValueError:
                messagebox.showerror("Validation Error", "Price, cost, and stock must be valid numbers")
                return
            
            # Create product object
            product = Product(
                id=self.selected_product.id if self.selected_product else None,
                name=name,
                description=self.description_text.get('1.0', tk.END).strip(),
                price=price,
                cost=cost,
                stock=stock,
                category=self.category_var.get(),
                image_url=self.image_url_var.get(),
                active=self.active_var.get()
            )
            
            # Save to database
            if self.selected_product:
                # Update existing product
                success = self.db_manager.update_product(product)
                if success:
                    messagebox.showinfo("Success", "Product updated successfully")
                else:
                    messagebox.showerror("Error", "Failed to update product")
            else:
                # Create new product
                product_id = self.db_manager.create_product(product)
                if product_id:
                    product.id = product_id
                    self.selected_product = product
                    messagebox.showinfo("Success", "Product created successfully")
                else:
                    messagebox.showerror("Error", "Failed to create product")
            
            # Refresh products list
            self.refresh_products()
            
        except Exception as e:
            self.logger.error(f"Error saving product: {e}")
            messagebox.showerror("Error", f"Failed to save product: {e}")
    
    def delete_product(self):
        """Delete selected product"""
        if not self.selected_product:
            messagebox.showwarning("No Selection", "Please select a product to delete")
            return
        
        # Confirm deletion
        result = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{self.selected_product.name}'?\nThis action cannot be undone."
        )
        
        if result:
            try:
                success = self.db_manager.delete_product(self.selected_product.id)
                if success:
                    messagebox.showinfo("Success", "Product deleted successfully")
                    self.new_product()  # Clear form
                    self.refresh_products()
                else:
                    messagebox.showerror("Error", "Failed to delete product")
            except Exception as e:
                self.logger.error(f"Error deleting product: {e}")
                messagebox.showerror("Error", f"Failed to delete product: {e}")
