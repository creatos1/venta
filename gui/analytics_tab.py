"""
Analytics and reporting tab for the Sales Automation Platform
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import pandas as pd
import numpy as np

class AnalyticsTab:
    """Analytics and reporting tab"""
    
    def __init__(self, parent, db_manager):
        self.parent = parent
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.refresh_analytics()
    
    def setup_ui(self):
        """Setup the analytics tab UI"""
        # Main container
        main_container = ttk.Frame(self.frame)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top controls frame
        controls_frame = ttk.Frame(main_container)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Date range selection
        ttk.Label(controls_frame, text="Date Range:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.date_range_var = tk.StringVar(value="last_30_days")
        date_combo = ttk.Combobox(controls_frame, textvariable=self.date_range_var, 
                                 values=["last_7_days", "last_30_days", "last_90_days", "all_time"],
                                 state="readonly", width=15)
        date_combo.pack(side=tk.LEFT, padx=(0, 10))
        date_combo.bind("<<ComboboxSelected>>", self.on_date_range_change)
        
        ttk.Button(controls_frame, text="Refresh", command=self.refresh_analytics).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Export Report", command=self.export_report).pack(side=tk.LEFT, padx=5)
        
        # Main content with notebook
        notebook = ttk.Notebook(main_container)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Overview tab
        self.setup_overview_tab(notebook)
        
        # Sales performance tab
        self.setup_sales_tab(notebook)
        
        # Product analysis tab
        self.setup_products_tab(notebook)
        
        # Platform comparison tab
        self.setup_platforms_tab(notebook)
    
    def setup_overview_tab(self, parent):
        """Setup overview tab with key metrics"""
        overview_frame = ttk.Frame(parent)
        parent.add(overview_frame, text="Overview")
        
        # KPI Cards frame
        kpi_frame = ttk.Frame(overview_frame)
        kpi_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Create KPI cards
        self.create_kpi_card(kpi_frame, "Total Revenue", "$0.00", "revenue_card")
        self.create_kpi_card(kpi_frame, "Total Sales", "0", "sales_card")
        self.create_kpi_card(kpi_frame, "Average Order", "$0.00", "avg_order_card")
        self.create_kpi_card(kpi_frame, "Active Products", "0", "products_card")
        
        # Charts frame
        charts_frame = ttk.Frame(overview_frame)
        charts_frame.pack(fill=tk.BOTH, expand=True)
        
        # Revenue trend chart
        self.create_revenue_chart(charts_frame)
    
    def setup_sales_tab(self, parent):
        """Setup sales performance tab"""
        sales_frame = ttk.Frame(parent)
        parent.add(sales_frame, text="Sales Performance")
        
        # Sales by time chart
        time_frame = ttk.LabelFrame(sales_frame, text="Sales Over Time")
        time_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.create_sales_time_chart(time_frame)
        
        # Sales by status
        status_frame = ttk.LabelFrame(sales_frame, text="Sales by Status")
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        self.create_sales_status_chart(status_frame)
    
    def setup_products_tab(self, parent):
        """Setup product analysis tab"""
        products_frame = ttk.Frame(parent)
        parent.add(products_frame, text="Product Analysis")
        
        # Top products table
        top_frame = ttk.LabelFrame(products_frame, text="Top Selling Products")
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.create_top_products_table(top_frame)
        
        # Product performance chart
        perf_frame = ttk.LabelFrame(products_frame, text="Product Performance")
        perf_frame.pack(fill=tk.BOTH, expand=True)
        
        self.create_product_performance_chart(perf_frame)
    
    def setup_platforms_tab(self, parent):
        """Setup platform comparison tab"""
        platforms_frame = ttk.Frame(parent)
        parent.add(platforms_frame, text="Platform Comparison")
        
        # Platform metrics
        metrics_frame = ttk.LabelFrame(platforms_frame, text="Platform Performance")
        metrics_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.create_platform_metrics_table(metrics_frame)
        
        # Platform charts
        chart_frame = ttk.LabelFrame(platforms_frame, text="Platform Revenue Distribution")
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        self.create_platform_chart(chart_frame)
    
    def create_kpi_card(self, parent, title, value, card_id):
        """Create KPI card widget"""
        card_frame = ttk.LabelFrame(parent, text=title)
        card_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        value_label = ttk.Label(card_frame, text=value, font=("Arial", 16, "bold"))
        value_label.pack(pady=10)
        
        # Store reference for updates
        setattr(self, card_id, value_label)
    
    def create_revenue_chart(self, parent):
        """Create revenue trend chart"""
        # Create matplotlib figure
        self.revenue_fig = Figure(figsize=(10, 4), dpi=100)
        self.revenue_ax = self.revenue_fig.add_subplot(111)
        
        # Create canvas
        canvas = FigureCanvasTkAgg(self.revenue_fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_sales_time_chart(self, parent):
        """Create sales over time chart"""
        self.sales_time_fig = Figure(figsize=(8, 4), dpi=100)
        self.sales_time_ax = self.sales_time_fig.add_subplot(111)
        
        canvas = FigureCanvasTkAgg(self.sales_time_fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_sales_status_chart(self, parent):
        """Create sales by status pie chart"""
        self.sales_status_fig = Figure(figsize=(6, 4), dpi=100)
        self.sales_status_ax = self.sales_status_fig.add_subplot(111)
        
        canvas = FigureCanvasTkAgg(self.sales_status_fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_top_products_table(self, parent):
        """Create top products table"""
        columns = ("Rank", "Product", "Units Sold", "Revenue", "Profit")
        self.top_products_tree = ttk.Treeview(parent, columns=columns, show="headings", height=8)
        
        # Configure columns
        for col in columns:
            self.top_products_tree.heading(col, text=col)
            self.top_products_tree.column(col, width=100)
        
        self.top_products_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.top_products_tree.yview)
        self.top_products_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_product_performance_chart(self, parent):
        """Create product performance bar chart"""
        self.product_perf_fig = Figure(figsize=(8, 4), dpi=100)
        self.product_perf_ax = self.product_perf_fig.add_subplot(111)
        
        canvas = FigureCanvasTkAgg(self.product_perf_fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_platform_metrics_table(self, parent):
        """Create platform metrics table"""
        columns = ("Platform", "Sales Count", "Revenue", "Avg Order Value", "Conversion %")
        self.platform_tree = ttk.Treeview(parent, columns=columns, show="headings", height=6)
        
        for col in columns:
            self.platform_tree.heading(col, text=col)
            self.platform_tree.column(col, width=120)
        
        self.platform_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_platform_chart(self, parent):
        """Create platform revenue pie chart"""
        self.platform_fig = Figure(figsize=(6, 4), dpi=100)
        self.platform_ax = self.platform_fig.add_subplot(111)
        
        canvas = FigureCanvasTkAgg(self.platform_fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def get_date_range(self):
        """Get start and end dates based on selected range"""
        end_date = datetime.now()
        
        if self.date_range_var.get() == "last_7_days":
            start_date = end_date - timedelta(days=7)
        elif self.date_range_var.get() == "last_30_days":
            start_date = end_date - timedelta(days=30)
        elif self.date_range_var.get() == "last_90_days":
            start_date = end_date - timedelta(days=90)
        else:  # all_time
            start_date = datetime(2020, 1, 1)
        
        return start_date, end_date
    
    def on_date_range_change(self, event=None):
        """Handle date range change"""
        self.refresh_analytics()
    
    def refresh_analytics(self):
        """Refresh all analytics data"""
        try:
            start_date, end_date = self.get_date_range()
            
            # Update KPI cards
            self.update_kpi_cards(start_date, end_date)
            
            # Update charts
            self.update_revenue_chart(start_date, end_date)
            self.update_sales_charts(start_date, end_date)
            self.update_product_analysis(start_date, end_date)
            self.update_platform_analysis(start_date, end_date)
            
        except Exception as e:
            self.logger.error(f"Error refreshing analytics: {e}")
            messagebox.showerror("Analytics Error", f"Failed to refresh analytics: {e}")
    
    def update_kpi_cards(self, start_date, end_date):
        """Update KPI card values"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Total revenue
                cursor.execute('''
                    SELECT COALESCE(SUM(total_amount), 0) as revenue
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                ''', (start_date.isoformat(), end_date.isoformat()))
                revenue = cursor.fetchone()[0]
                self.revenue_card.config(text=f"${revenue:,.2f}")
                
                # Total sales count
                cursor.execute('''
                    SELECT COUNT(*) as count
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                ''', (start_date.isoformat(), end_date.isoformat()))
                sales_count = cursor.fetchone()[0]
                self.sales_card.config(text=str(sales_count))
                
                # Average order value
                if sales_count > 0:
                    avg_order = revenue / sales_count
                    self.avg_order_card.config(text=f"${avg_order:.2f}")
                else:
                    self.avg_order_card.config(text="$0.00")
                
                # Active products
                cursor.execute('SELECT COUNT(*) FROM products WHERE active = 1')
                active_products = cursor.fetchone()[0]
                self.products_card.config(text=str(active_products))
                
        except Exception as e:
            self.logger.error(f"Error updating KPI cards: {e}")
    
    def update_revenue_chart(self, start_date, end_date):
        """Update revenue trend chart"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get daily revenue data
                cursor.execute('''
                    SELECT DATE(created_at) as date, SUM(total_amount) as daily_revenue
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY DATE(created_at)
                    ORDER BY date
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                data = cursor.fetchall()
                
                if data:
                    dates = [datetime.strptime(row[0], '%Y-%m-%d') for row in data]
                    revenues = [row[1] for row in data]
                    
                    self.revenue_ax.clear()
                    self.revenue_ax.plot(dates, revenues, marker='o', linewidth=2, color='#2E86AB')
                    self.revenue_ax.set_title('Revenue Trend')
                    self.revenue_ax.set_xlabel('Date')
                    self.revenue_ax.set_ylabel('Revenue ($)')
                    self.revenue_ax.grid(True, alpha=0.3)
                    
                    # Format dates on x-axis
                    self.revenue_fig.autofmt_xdate()
                else:
                    self.revenue_ax.clear()
                    self.revenue_ax.text(0.5, 0.5, 'No data available', 
                                       ha='center', va='center', transform=self.revenue_ax.transAxes)
                
                self.revenue_fig.tight_layout()
                self.revenue_fig.canvas.draw()
                
        except Exception as e:
            self.logger.error(f"Error updating revenue chart: {e}")
    
    def update_sales_charts(self, start_date, end_date):
        """Update sales-related charts"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Sales over time (hourly)
                cursor.execute('''
                    SELECT strftime('%H', created_at) as hour, COUNT(*) as count
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY hour
                    ORDER BY hour
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                hourly_data = cursor.fetchall()
                
                if hourly_data:
                    hours = [int(row[0]) for row in hourly_data]
                    counts = [row[1] for row in hourly_data]
                    
                    self.sales_time_ax.clear()
                    self.sales_time_ax.bar(hours, counts, color='#A23B72', alpha=0.7)
                    self.sales_time_ax.set_title('Sales by Hour of Day')
                    self.sales_time_ax.set_xlabel('Hour')
                    self.sales_time_ax.set_ylabel('Number of Sales')
                    self.sales_time_ax.set_xticks(range(0, 24, 2))
                
                # Sales by status
                cursor.execute('''
                    SELECT status, COUNT(*) as count
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY status
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                status_data = cursor.fetchall()
                
                if status_data:
                    statuses = [row[0] for row in status_data]
                    counts = [row[1] for row in status_data]
                    
                    self.sales_status_ax.clear()
                    colors = ['#F18F01', '#C73E1D', '#2E86AB', '#A23B72', '#F24236']
                    self.sales_status_ax.pie(counts, labels=statuses, autopct='%1.1f%%', colors=colors[:len(statuses)])
                    self.sales_status_ax.set_title('Sales by Status')
                
                self.sales_time_fig.tight_layout()
                self.sales_time_fig.canvas.draw()
                
                self.sales_status_fig.tight_layout()
                self.sales_status_fig.canvas.draw()
                
        except Exception as e:
            self.logger.error(f"Error updating sales charts: {e}")
    
    def update_product_analysis(self, start_date, end_date):
        """Update product analysis data"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Top products
                cursor.execute('''
                    SELECT p.name, SUM(s.quantity) as units_sold, 
                           SUM(s.total_amount) as revenue,
                           SUM(s.total_amount - (p.cost * s.quantity)) as profit
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.created_at BETWEEN ? AND ?
                    GROUP BY p.id, p.name
                    ORDER BY revenue DESC
                    LIMIT 10
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                top_products = cursor.fetchall()
                
                # Clear and populate top products table
                for item in self.top_products_tree.get_children():
                    self.top_products_tree.delete(item)
                
                for i, (name, units, revenue, profit) in enumerate(top_products, 1):
                    self.top_products_tree.insert("", tk.END, values=(
                        i,
                        name,
                        int(units),
                        f"${revenue:.2f}",
                        f"${profit:.2f}" if profit else "$0.00"
                    ))
                
                # Product performance chart
                if top_products:
                    names = [row[0][:15] + '...' if len(row[0]) > 15 else row[0] for row in top_products[:5]]
                    revenues = [row[2] for row in top_products[:5]]
                    
                    self.product_perf_ax.clear()
                    bars = self.product_perf_ax.bar(range(len(names)), revenues, color='#2E86AB', alpha=0.7)
                    self.product_perf_ax.set_title('Top 5 Products by Revenue')
                    self.product_perf_ax.set_xlabel('Products')
                    self.product_perf_ax.set_ylabel('Revenue ($)')
                    self.product_perf_ax.set_xticks(range(len(names)))
                    self.product_perf_ax.set_xticklabels(names, rotation=45, ha='right')
                    
                    # Add value labels on bars
                    for bar, revenue in zip(bars, revenues):
                        height = bar.get_height()
                        self.product_perf_ax.text(bar.get_x() + bar.get_width()/2., height,
                                                f'${revenue:.0f}', ha='center', va='bottom')
                
                self.product_perf_fig.tight_layout()
                self.product_perf_fig.canvas.draw()
                
        except Exception as e:
            self.logger.error(f"Error updating product analysis: {e}")
    
    def update_platform_analysis(self, start_date, end_date):
        """Update platform analysis data"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Platform metrics
                cursor.execute('''
                    SELECT platform, 
                           COUNT(*) as sales_count,
                           SUM(total_amount) as revenue,
                           AVG(total_amount) as avg_order_value
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ? AND platform IS NOT NULL
                    GROUP BY platform
                    ORDER BY revenue DESC
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                platform_data = cursor.fetchall()
                
                # Clear and populate platform table
                for item in self.platform_tree.get_children():
                    self.platform_tree.delete(item)
                
                total_revenue = sum(row[2] for row in platform_data)
                
                for platform, count, revenue, avg_order in platform_data:
                    conversion = (revenue / total_revenue * 100) if total_revenue > 0 else 0
                    
                    self.platform_tree.insert("", tk.END, values=(
                        platform.title() if platform else 'Unknown',
                        int(count),
                        f"${revenue:.2f}",
                        f"${avg_order:.2f}",
                        f"{conversion:.1f}%"
                    ))
                
                # Platform pie chart
                if platform_data and total_revenue > 0:
                    platforms = [row[0].title() if row[0] else 'Unknown' for row in platform_data]
                    revenues = [row[2] for row in platform_data]
                    
                    self.platform_ax.clear()
                    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#F24236']
                    self.platform_ax.pie(revenues, labels=platforms, autopct='%1.1f%%', 
                                       colors=colors[:len(platforms)])
                    self.platform_ax.set_title('Revenue by Platform')
                
                self.platform_fig.tight_layout()
                self.platform_fig.canvas.draw()
                
        except Exception as e:
            self.logger.error(f"Error updating platform analysis: {e}")
    
    def export_report(self):
        """Export analytics report"""
        try:
            from tkinter import filedialog
            import csv
            
            # Get date range
            start_date, end_date = self.get_date_range()
            
            # Ask for save location
            file_path = filedialog.asksaveasfilename(
                title="Export Analytics Report",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if not file_path:
                return
            
            # Generate report data
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get comprehensive sales data
                cursor.execute('''
                    SELECT s.created_at, p.name as product_name, s.quantity, s.unit_price, 
                           s.total_amount, s.platform, s.status, s.customer_name
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.created_at BETWEEN ? AND ?
                    ORDER BY s.created_at DESC
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                sales_data = cursor.fetchall()
            
            # Write to CSV
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Header
                writer.writerow(['Date', 'Product', 'Quantity', 'Unit Price', 'Total Amount', 
                               'Platform', 'Status', 'Customer'])
                
                # Data
                for row in sales_data:
                    writer.writerow([
                        datetime.fromisoformat(row[0]).strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                        row[1], row[2], row[3], row[4], row[5] or '', row[6], row[7] or ''
                    ])
            
            messagebox.showinfo("Export Complete", f"Analytics report exported to {file_path}")
            
        except Exception as e:
            self.logger.error(f"Error exporting report: {e}")
            messagebox.showerror("Export Error", f"Failed to export report: {e}")
