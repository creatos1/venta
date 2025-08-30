"""
Sales analytics and reporting module
Provides comprehensive sales analysis and insights
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import json

class SalesAnalyzer:
    """Comprehensive sales analytics and reporting"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
    
    def get_sales_overview(self, start_date: datetime = None, end_date: datetime = None) -> Dict[str, Any]:
        """Get comprehensive sales overview"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Basic metrics
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_sales,
                        SUM(total_amount) as total_revenue,
                        AVG(total_amount) as avg_order_value,
                        SUM(quantity) as total_units_sold
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                basic_metrics = dict(cursor.fetchone())
                
                # Revenue by period comparison
                prev_start = start_date - (end_date - start_date)
                cursor.execute('''
                    SELECT SUM(total_amount) as prev_revenue
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                ''', (prev_start.isoformat(), start_date.isoformat()))
                
                prev_revenue = cursor.fetchone()[0] or 0
                
                # Calculate growth
                current_revenue = basic_metrics['total_revenue'] or 0
                if prev_revenue > 0:
                    revenue_growth = ((current_revenue - prev_revenue) / prev_revenue) * 100
                else:
                    revenue_growth = 0 if current_revenue == 0 else 100
                
                return {
                    **basic_metrics,
                    'revenue_growth_percentage': round(revenue_growth, 2),
                    'period_start': start_date.isoformat(),
                    'period_end': end_date.isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Error getting sales overview: {e}")
            return {}
    
    def get_sales_by_platform(self, start_date: datetime = None, end_date: datetime = None) -> List[Dict[str, Any]]:
        """Analyze sales performance by platform"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT 
                        COALESCE(platform, 'Unknown') as platform,
                        COUNT(*) as sales_count,
                        SUM(total_amount) as revenue,
                        AVG(total_amount) as avg_order_value,
                        SUM(quantity) as units_sold,
                        COUNT(DISTINCT customer_phone) as unique_customers
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY COALESCE(platform, 'Unknown')
                    ORDER BY revenue DESC
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                platforms = []
                total_revenue = 0
                
                for row in cursor.fetchall():
                    platform_data = dict(row)
                    platforms.append(platform_data)
                    total_revenue += platform_data['revenue'] or 0
                
                # Calculate percentages
                for platform in platforms:
                    if total_revenue > 0:
                        platform['revenue_percentage'] = round((platform['revenue'] / total_revenue) * 100, 2)
                    else:
                        platform['revenue_percentage'] = 0
                
                return platforms
                
        except Exception as e:
            self.logger.error(f"Error analyzing sales by platform: {e}")
            return []
    
    def get_top_products(self, limit: int = 10, start_date: datetime = None, end_date: datetime = None) -> List[Dict[str, Any]]:
        """Get top-selling products analysis"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT 
                        p.id,
                        p.name,
                        p.category,
                        p.price,
                        p.cost,
                        SUM(s.quantity) as units_sold,
                        COUNT(s.id) as orders_count,
                        SUM(s.total_amount) as revenue,
                        SUM(s.total_amount - (p.cost * s.quantity)) as profit,
                        AVG(s.total_amount) as avg_order_value
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.created_at BETWEEN ? AND ?
                    GROUP BY p.id, p.name, p.category, p.price, p.cost
                    ORDER BY revenue DESC
                    LIMIT ?
                ''', (start_date.isoformat(), end_date.isoformat(), limit))
                
                products = []
                for row in cursor.fetchall():
                    product_data = dict(row)
                    
                    # Calculate profit margin
                    if product_data['revenue'] and product_data['revenue'] > 0:
                        product_data['profit_margin'] = round((product_data['profit'] / product_data['revenue']) * 100, 2)
                    else:
                        product_data['profit_margin'] = 0
                    
                    products.append(product_data)
                
                return products
                
        except Exception as e:
            self.logger.error(f"Error getting top products: {e}")
            return []
    
    def get_sales_trends(self, days: int = 30) -> Dict[str, Any]:
        """Analyze sales trends over time"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Daily sales data
                cursor.execute('''
                    SELECT 
                        DATE(created_at) as date,
                        COUNT(*) as sales_count,
                        SUM(total_amount) as daily_revenue,
                        AVG(total_amount) as avg_order_value
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY DATE(created_at)
                    ORDER BY date
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                daily_data = [dict(row) for row in cursor.fetchall()]
                
                # Hourly distribution
                cursor.execute('''
                    SELECT 
                        strftime('%H', created_at) as hour,
                        COUNT(*) as sales_count,
                        SUM(total_amount) as revenue
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY hour
                    ORDER BY hour
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                hourly_data = [dict(row) for row in cursor.fetchall()]
                
                # Day of week distribution
                cursor.execute('''
                    SELECT 
                        strftime('%w', created_at) as day_of_week,
                        COUNT(*) as sales_count,
                        SUM(total_amount) as revenue
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY day_of_week
                    ORDER BY day_of_week
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                dow_data = [dict(row) for row in cursor.fetchall()]
                
                # Convert day numbers to names
                day_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
                for item in dow_data:
                    item['day_name'] = day_names[int(item['day_of_week'])]
                
                return {
                    'daily_sales': daily_data,
                    'hourly_distribution': hourly_data,
                    'day_of_week_distribution': dow_data,
                    'period_days': days
                }
                
        except Exception as e:
            self.logger.error(f"Error analyzing sales trends: {e}")
            return {}
    
    def get_customer_analytics(self, start_date: datetime = None, end_date: datetime = None) -> Dict[str, Any]:
        """Analyze customer behavior and segments"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=90)
            if not end_date:
                end_date = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Customer metrics
                cursor.execute('''
                    SELECT 
                        COUNT(DISTINCT customer_phone) as total_customers,
                        COUNT(DISTINCT CASE WHEN s.created_at BETWEEN ? AND ? THEN customer_phone END) as active_customers,
                        AVG(customer_orders.order_count) as avg_orders_per_customer,
                        AVG(customer_orders.customer_value) as avg_customer_value
                    FROM (
                        SELECT 
                            customer_phone,
                            COUNT(*) as order_count,
                            SUM(total_amount) as customer_value
                        FROM sales
                        GROUP BY customer_phone
                    ) customer_orders
                    JOIN sales s ON customer_orders.customer_phone = s.customer_phone
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                customer_metrics = dict(cursor.fetchone())
                
                # Customer segments by purchase frequency
                cursor.execute('''
                    SELECT 
                        CASE 
                            WHEN order_count >= 5 THEN 'Frequent'
                            WHEN order_count >= 2 THEN 'Regular'
                            ELSE 'Occasional'
                        END as segment,
                        COUNT(*) as customer_count,
                        AVG(customer_value) as avg_value,
                        SUM(customer_value) as total_value
                    FROM (
                        SELECT 
                            customer_phone,
                            COUNT(*) as order_count,
                            SUM(total_amount) as customer_value
                        FROM sales
                        WHERE created_at BETWEEN ? AND ?
                        GROUP BY customer_phone
                    ) customer_summary
                    GROUP BY 
                        CASE 
                            WHEN order_count >= 5 THEN 'Frequent'
                            WHEN order_count >= 2 THEN 'Regular'
                            ELSE 'Occasional'
                        END
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                segments = [dict(row) for row in cursor.fetchall()]
                
                # Customer lifetime value distribution
                cursor.execute('''
                    SELECT 
                        CASE 
                            WHEN customer_value >= 1000 THEN 'High Value (>$1000)'
                            WHEN customer_value >= 500 THEN 'Medium Value ($500-$1000)'
                            WHEN customer_value >= 100 THEN 'Low Value ($100-$500)'
                            ELSE 'Entry Level (<$100)'
                        END as value_segment,
                        COUNT(*) as customer_count,
                        AVG(customer_value) as avg_value
                    FROM (
                        SELECT 
                            customer_phone,
                            SUM(total_amount) as customer_value
                        FROM sales
                        GROUP BY customer_phone
                    ) customer_ltv
                    GROUP BY 
                        CASE 
                            WHEN customer_value >= 1000 THEN 'High Value (>$1000)'
                            WHEN customer_value >= 500 THEN 'Medium Value ($500-$1000)'
                            WHEN customer_value >= 100 THEN 'Low Value ($100-$500)'
                            ELSE 'Entry Level (<$100)'
                        END
                    ORDER BY avg_value DESC
                ''')
                
                value_segments = [dict(row) for row in cursor.fetchall()]
                
                return {
                    'metrics': customer_metrics,
                    'frequency_segments': segments,
                    'value_segments': value_segments
                }
                
        except Exception as e:
            self.logger.error(f"Error analyzing customer data: {e}")
            return {}
    
    def get_inventory_performance(self) -> List[Dict[str, Any]]:
        """Analyze inventory performance and stock status"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get product performance with stock analysis
                cursor.execute('''
                    SELECT 
                        p.id,
                        p.name,
                        p.category,
                        p.stock,
                        p.price,
                        p.cost,
                        COALESCE(sales_data.units_sold, 0) as units_sold_30d,
                        COALESCE(sales_data.revenue, 0) as revenue_30d,
                        COALESCE(sales_data.last_sale, '') as last_sale_date,
                        CASE 
                            WHEN p.stock = 0 THEN 'Out of Stock'
                            WHEN p.stock <= 5 THEN 'Low Stock'
                            WHEN p.stock <= 20 THEN 'Medium Stock'
                            ELSE 'Good Stock'
                        END as stock_status
                    FROM products p
                    LEFT JOIN (
                        SELECT 
                            product_id,
                            SUM(quantity) as units_sold,
                            SUM(total_amount) as revenue,
                            MAX(created_at) as last_sale
                        FROM sales
                        WHERE created_at >= datetime('now', '-30 days')
                        GROUP BY product_id
                    ) sales_data ON p.id = sales_data.product_id
                    WHERE p.active = 1
                    ORDER BY sales_data.units_sold DESC NULLS LAST
                ''')
                
                products = []
                for row in cursor.fetchall():
                    product_data = dict(row)
                    
                    # Calculate inventory turnover (simplified)
                    if product_data['stock'] > 0 and product_data['units_sold_30d'] > 0:
                        # Monthly turnover rate
                        product_data['turnover_rate'] = round(product_data['units_sold_30d'] / product_data['stock'], 2)
                    else:
                        product_data['turnover_rate'] = 0
                    
                    # Calculate profit margin
                    if product_data['price'] > product_data['cost']:
                        product_data['profit_margin'] = round(((product_data['price'] - product_data['cost']) / product_data['price']) * 100, 2)
                    else:
                        product_data['profit_margin'] = 0
                    
                    products.append(product_data)
                
                return products
                
        except Exception as e:
            self.logger.error(f"Error analyzing inventory performance: {e}")
            return []
    
    def get_profitability_analysis(self, start_date: datetime = None, end_date: datetime = None) -> Dict[str, Any]:
        """Comprehensive profitability analysis"""
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Overall profitability
                cursor.execute('''
                    SELECT 
                        SUM(s.total_amount) as total_revenue,
                        SUM(p.cost * s.quantity) as total_cost,
                        SUM(s.total_amount - (p.cost * s.quantity)) as total_profit,
                        COUNT(s.id) as total_sales
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.created_at BETWEEN ? AND ?
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                overall = dict(cursor.fetchone())
                
                if overall['total_revenue'] and overall['total_revenue'] > 0:
                    overall['profit_margin'] = round((overall['total_profit'] / overall['total_revenue']) * 100, 2)
                else:
                    overall['profit_margin'] = 0
                
                # Profitability by category
                cursor.execute('''
                    SELECT 
                        COALESCE(p.category, 'Uncategorized') as category,
                        SUM(s.total_amount) as revenue,
                        SUM(p.cost * s.quantity) as cost,
                        SUM(s.total_amount - (p.cost * s.quantity)) as profit,
                        COUNT(s.id) as sales_count
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.created_at BETWEEN ? AND ?
                    GROUP BY COALESCE(p.category, 'Uncategorized')
                    ORDER BY profit DESC
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                categories = []
                for row in cursor.fetchall():
                    cat_data = dict(row)
                    if cat_data['revenue'] > 0:
                        cat_data['profit_margin'] = round((cat_data['profit'] / cat_data['revenue']) * 100, 2)
                    else:
                        cat_data['profit_margin'] = 0
                    categories.append(cat_data)
                
                # Most profitable products
                cursor.execute('''
                    SELECT 
                        p.name,
                        p.category,
                        SUM(s.quantity) as units_sold,
                        SUM(s.total_amount) as revenue,
                        SUM(s.total_amount - (p.cost * s.quantity)) as profit,
                        (SUM(s.total_amount - (p.cost * s.quantity)) / SUM(s.total_amount)) * 100 as profit_margin
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.created_at BETWEEN ? AND ?
                    GROUP BY p.id, p.name, p.category
                    HAVING revenue > 0
                    ORDER BY profit DESC
                    LIMIT 10
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                top_profitable = [dict(row) for row in cursor.fetchall()]
                
                return {
                    'overall': overall,
                    'by_category': categories,
                    'top_profitable_products': top_profitable
                }
                
        except Exception as e:
            self.logger.error(f"Error analyzing profitability: {e}")
            return {}
    
    def get_performance_forecast(self, days_ahead: int = 30) -> Dict[str, Any]:
        """Generate performance forecast based on historical trends"""
        try:
            # Get historical data for trend analysis
            end_date = datetime.now()
            start_date = end_date - timedelta(days=60)  # Use 60 days of history
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get daily sales for trend calculation
                cursor.execute('''
                    SELECT 
                        DATE(created_at) as date,
                        COUNT(*) as sales_count,
                        SUM(total_amount) as revenue
                    FROM sales 
                    WHERE created_at BETWEEN ? AND ?
                    GROUP BY DATE(created_at)
                    ORDER BY date
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                daily_data = [dict(row) for row in cursor.fetchall()]
                
                if len(daily_data) < 7:  # Not enough data for forecast
                    return {
                        'forecast_available': False,
                        'message': 'Insufficient historical data for forecasting'
                    }
                
                # Simple linear trend calculation
                revenues = [d['revenue'] for d in daily_data]
                sales_counts = [d['sales_count'] for d in daily_data]
                
                # Calculate average growth rate
                if len(revenues) > 1:
                    revenue_growth_rate = self._calculate_growth_rate(revenues)
                    sales_growth_rate = self._calculate_growth_rate(sales_counts)
                else:
                    revenue_growth_rate = 0
                    sales_growth_rate = 0
                
                # Current averages
                current_avg_revenue = sum(revenues[-7:]) / min(7, len(revenues))  # Last 7 days average
                current_avg_sales = sum(sales_counts[-7:]) / min(7, len(sales_counts))
                
                # Forecast
                forecasted_daily_revenue = max(0, current_avg_revenue * (1 + revenue_growth_rate))
                forecasted_daily_sales = max(0, current_avg_sales * (1 + sales_growth_rate))
                
                forecast_total_revenue = forecasted_daily_revenue * days_ahead
                forecast_total_sales = forecasted_daily_sales * days_ahead
                
                return {
                    'forecast_available': True,
                    'period_days': days_ahead,
                    'forecasted_daily_revenue': round(forecasted_daily_revenue, 2),
                    'forecasted_daily_sales': round(forecasted_daily_sales),
                    'forecasted_total_revenue': round(forecast_total_revenue, 2),
                    'forecasted_total_sales': round(forecast_total_sales),
                    'confidence_level': self._calculate_confidence_level(daily_data),
                    'based_on_days': len(daily_data)
                }
                
        except Exception as e:
            self.logger.error(f"Error generating forecast: {e}")
            return {'forecast_available': False, 'error': str(e)}
    
    def _calculate_growth_rate(self, values: List[float]) -> float:
        """Calculate simple growth rate from a list of values"""
        if len(values) < 2:
            return 0
        
        # Use linear regression slope as growth rate
        n = len(values)
        x_sum = sum(range(n))
        y_sum = sum(values)
        xy_sum = sum(i * values[i] for i in range(n))
        x2_sum = sum(i * i for i in range(n))
        
        if n * x2_sum - x_sum * x_sum == 0:
            return 0
        
        slope = (n * xy_sum - x_sum * y_sum) / (n * x2_sum - x_sum * x_sum)
        
        # Convert slope to growth rate
        avg_value = y_sum / n
        if avg_value != 0:
            return slope / avg_value
        return 0
    
    def _calculate_confidence_level(self, daily_data: List[Dict]) -> str:
        """Calculate confidence level for forecast"""
        if len(daily_data) < 7:
            return "Low"
        elif len(daily_data) < 30:
            return "Medium"
        else:
            return "High"
    
    def generate_insights(self, start_date: datetime = None, end_date: datetime = None) -> List[str]:
        """Generate actionable business insights"""
        insights = []
        
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # Get various analytics
            overview = self.get_sales_overview(start_date, end_date)
            platforms = self.get_sales_by_platform(start_date, end_date)
            top_products = self.get_top_products(5, start_date, end_date)
            inventory = self.get_inventory_performance()
            
            # Revenue insights
            if overview.get('revenue_growth_percentage', 0) > 10:
                insights.append(f"📈 Excellent growth! Revenue increased by {overview['revenue_growth_percentage']:.1f}% compared to the previous period.")
            elif overview.get('revenue_growth_percentage', 0) < -10:
                insights.append(f"📉 Revenue declined by {abs(overview['revenue_growth_percentage']):.1f}%. Consider reviewing pricing or marketing strategies.")
            
            # Platform insights
            if platforms:
                best_platform = max(platforms, key=lambda x: x['revenue'] or 0)
                insights.append(f"🏆 {best_platform['platform']} is your top performing platform with ${best_platform['revenue']:.2f} in revenue.")
                
                if len(platforms) > 1:
                    platform_revenues = [p['revenue'] or 0 for p in platforms]
                    if max(platform_revenues) > sum(platform_revenues) * 0.7:
                        insights.append("⚠️ Your sales are heavily concentrated on one platform. Consider diversifying to reduce risk.")
            
            # Product insights
            if top_products:
                best_product = top_products[0]
                insights.append(f"⭐ '{best_product['name']}' is your best seller with {best_product['units_sold']} units sold.")
                
                high_margin_products = [p for p in top_products if p.get('profit_margin', 0) > 50]
                if high_margin_products:
                    insights.append(f"💰 You have {len(high_margin_products)} high-margin products (>50% profit). Focus marketing efforts on these.")
            
            # Inventory insights
            low_stock_products = [p for p in inventory if p['stock_status'] in ['Out of Stock', 'Low Stock']]
            if low_stock_products:
                insights.append(f"📦 {len(low_stock_products)} products need restocking. Don't miss out on potential sales!")
            
            fast_movers = [p for p in inventory if p.get('turnover_rate', 0) > 2]
            if fast_movers:
                insights.append(f"🚀 {len(fast_movers)} products are fast-moving (high turnover). Ensure adequate stock levels.")
            
            # Customer insights
            if overview.get('avg_order_value'):
                aov = overview['avg_order_value']
                if aov < 50:
                    insights.append("💡 Consider implementing upselling strategies to increase average order value.")
                elif aov > 200:
                    insights.append("🎯 Great average order value! Your premium positioning is working well.")
            
            if not insights:
                insights.append("📊 Your business is performing steadily. Keep monitoring key metrics for opportunities.")
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Error generating insights: {e}")
            return ["❌ Unable to generate insights due to data processing error."]
