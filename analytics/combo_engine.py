"""
Combo suggestion engine for dynamic product recommendations
Analyzes purchase patterns and applies combo rules for intelligent suggestions
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import json

from models import Product, ComboRule

class ComboEngine:
    """Dynamic combo suggestion engine"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
    
    def get_suggestions_for_product(self, product_id: int, customer_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get combo suggestions for a specific product"""
        try:
            suggestions = []
            
            # Get rule-based suggestions
            rule_suggestions = self.get_rule_based_suggestions(product_id)
            suggestions.extend(rule_suggestions)
            
            # Get data-driven suggestions
            pattern_suggestions = self.get_pattern_based_suggestions(product_id)
            suggestions.extend(pattern_suggestions)
            
            # Get personalized suggestions if customer provided
            if customer_id:
                personal_suggestions = self.get_personalized_suggestions(product_id, customer_id)
                suggestions.extend(personal_suggestions)
            
            # Remove duplicates and sort by relevance
            suggestions = self.deduplicate_and_rank_suggestions(suggestions)
            
            return suggestions[:5]  # Return top 5 suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting suggestions for product {product_id}: {e}")
            return []
    
    def get_rule_based_suggestions(self, product_id: int) -> List[Dict[str, Any]]:
        """Get suggestions based on predefined combo rules"""
        try:
            suggestions = []
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get active combo rules for this product
                cursor.execute('''
                    SELECT cr.*, p.name as suggested_product_name, p.price as suggested_product_price
                    FROM combo_rules cr
                    JOIN products p ON cr.suggested_product_id = p.id
                    WHERE cr.trigger_product_id = ? 
                    AND cr.active = 1 
                    AND p.active = 1
                    ORDER BY cr.discount_percentage DESC
                ''', (product_id,))
                
                for row in cursor.fetchall():
                    suggestion = {
                        'type': 'rule_based',
                        'rule_id': row['id'],
                        'suggested_product_id': row['suggested_product_id'],
                        'suggested_product_name': row['suggested_product_name'],
                        'original_price': row['suggested_product_price'],
                        'discount_percentage': row['discount_percentage'],
                        'discounted_price': row['suggested_product_price'] * (1 - row['discount_percentage'] / 100),
                        'rule_name': row['rule_name'],
                        'confidence_score': 90,  # High confidence for rule-based
                        'reason': f"Special combo: {row['rule_name']}"
                    }
                    suggestions.append(suggestion)
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting rule-based suggestions: {e}")
            return []
    
    def get_pattern_based_suggestions(self, product_id: int) -> List[Dict[str, Any]]:
        """Get suggestions based on purchase patterns analysis"""
        try:
            suggestions = []
            
            # Analyze what products are frequently bought together
            frequent_pairs = self.analyze_frequent_pairs(product_id)
            
            for pair in frequent_pairs:
                product = self.db_manager.get_product(pair['suggested_product_id'])
                if product and product.active:
                    # Calculate dynamic discount based on frequency
                    base_discount = min(15, pair['frequency'] * 2)  # Max 15% discount
                    
                    suggestion = {
                        'type': 'pattern_based',
                        'suggested_product_id': product.id,
                        'suggested_product_name': product.name,
                        'original_price': product.price,
                        'discount_percentage': base_discount,
                        'discounted_price': product.price * (1 - base_discount / 100),
                        'confidence_score': min(85, pair['frequency'] * 10),  # Max 85% confidence
                        'reason': f"Frequently bought together ({pair['frequency']} times)"
                    }
                    suggestions.append(suggestion)
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting pattern-based suggestions: {e}")
            return []
    
    def get_personalized_suggestions(self, product_id: int, customer_id: int) -> List[Dict[str, Any]]:
        """Get personalized suggestions based on customer history"""
        try:
            suggestions = []
            
            # Get customer's purchase history
            customer_history = self.get_customer_purchase_history(customer_id)
            if not customer_history:
                return suggestions
            
            # Find products in similar categories that customer hasn't bought
            target_product = self.db_manager.get_product(product_id)
            if not target_product:
                return suggestions
            
            purchased_product_ids = {p['product_id'] for p in customer_history}
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Find complementary products in same or related categories
                cursor.execute('''
                    SELECT p.*, 
                           COUNT(s.id) as popularity_score
                    FROM products p
                    LEFT JOIN sales s ON p.id = s.product_id
                    WHERE p.category = ? 
                    AND p.id != ? 
                    AND p.id NOT IN ({})
                    AND p.active = 1
                    GROUP BY p.id
                    ORDER BY popularity_score DESC
                    LIMIT 3
                '''.format(','.join('?' * len(purchased_product_ids))), 
                [target_product.category, product_id] + list(purchased_product_ids))
                
                for row in cursor.fetchall():
                    # Calculate personalized discount based on customer loyalty
                    customer_orders = len(customer_history)
                    loyalty_discount = min(20, customer_orders * 2)  # Up to 20% for loyal customers
                    
                    suggestion = {
                        'type': 'personalized',
                        'suggested_product_id': row['id'],
                        'suggested_product_name': row['name'],
                        'original_price': row['price'],
                        'discount_percentage': loyalty_discount,
                        'discounted_price': row['price'] * (1 - loyalty_discount / 100),
                        'confidence_score': min(80, customer_orders * 5),  # Max 80% confidence
                        'reason': f"Recommended for you (loyal customer discount)"
                    }
                    suggestions.append(suggestion)
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting personalized suggestions: {e}")
            return []
    
    def analyze_frequent_pairs(self, product_id: int, min_frequency: int = 2) -> List[Dict[str, Any]]:
        """Analyze products frequently bought together"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Find products bought by customers who also bought the target product
                cursor.execute('''
                    SELECT 
                        s2.product_id as suggested_product_id,
                        COUNT(*) as frequency,
                        p.name as product_name
                    FROM sales s1
                    JOIN sales s2 ON s1.customer_phone = s2.customer_phone
                    JOIN products p ON s2.product_id = p.id
                    WHERE s1.product_id = ?
                    AND s2.product_id != ?
                    AND p.active = 1
                    AND s2.created_at >= datetime('now', '-90 days')  -- Last 90 days
                    GROUP BY s2.product_id, p.name
                    HAVING frequency >= ?
                    ORDER BY frequency DESC
                    LIMIT 5
                ''', (product_id, product_id, min_frequency))
                
                pairs = []
                for row in cursor.fetchall():
                    pairs.append({
                        'suggested_product_id': row['suggested_product_id'],
                        'frequency': row['frequency'],
                        'product_name': row['product_name']
                    })
                
                return pairs
                
        except Exception as e:
            self.logger.error(f"Error analyzing frequent pairs: {e}")
            return []
    
    def get_customer_purchase_history(self, customer_id: int) -> List[Dict[str, Any]]:
        """Get customer's purchase history"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT s.product_id, s.created_at, s.total_amount, p.name, p.category
                    FROM sales s
                    JOIN products p ON s.product_id = p.id
                    WHERE s.customer_phone = (SELECT phone FROM customers WHERE id = ?)
                    ORDER BY s.created_at DESC
                ''', (customer_id,))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            self.logger.error(f"Error getting customer purchase history: {e}")
            return []
    
    def deduplicate_and_rank_suggestions(self, suggestions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicates and rank suggestions by relevance"""
        try:
            # Remove duplicates based on suggested_product_id
            seen = set()
            unique_suggestions = []
            
            for suggestion in suggestions:
                product_id = suggestion['suggested_product_id']
                if product_id not in seen:
                    seen.add(product_id)
                    unique_suggestions.append(suggestion)
            
            # Sort by confidence score and discount percentage
            unique_suggestions.sort(key=lambda x: (x['confidence_score'], x['discount_percentage']), reverse=True)
            
            return unique_suggestions
            
        except Exception as e:
            self.logger.error(f"Error deduplicating suggestions: {e}")
            return suggestions
    
    def create_combo_rule(self, trigger_product_id: int, suggested_product_id: int, 
                         discount_percentage: float, rule_name: str) -> bool:
        """Create a new combo rule"""
        try:
            # Validate products exist
            trigger_product = self.db_manager.get_product(trigger_product_id)
            suggested_product = self.db_manager.get_product(suggested_product_id)
            
            if not trigger_product or not suggested_product:
                self.logger.error("One or both products don't exist")
                return False
            
            # Create combo rule
            combo_rule = ComboRule(
                trigger_product_id=trigger_product_id,
                suggested_product_id=suggested_product_id,
                discount_percentage=discount_percentage,
                rule_name=rule_name,
                active=True
            )
            
            rule_id = self.db_manager.create_combo_rule(combo_rule)
            
            if rule_id:
                self.logger.info(f"Created combo rule: {rule_name}")
                return True
            else:
                return False
                
        except Exception as e:
            self.logger.error(f"Error creating combo rule: {e}")
            return False
    
    def analyze_combo_performance(self, days: int = 30) -> Dict[str, Any]:
        """Analyze the performance of combo suggestions"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get combo rule performance
                cursor.execute('''
                    SELECT 
                        cr.id,
                        cr.rule_name,
                        p1.name as trigger_product,
                        p2.name as suggested_product,
                        cr.discount_percentage,
                        COUNT(s1.id) as trigger_sales,
                        COUNT(s2.id) as suggested_sales,
                        CASE 
                            WHEN COUNT(s1.id) > 0 THEN 
                                ROUND((COUNT(s2.id) * 100.0) / COUNT(s1.id), 2)
                            ELSE 0 
                        END as conversion_rate
                    FROM combo_rules cr
                    JOIN products p1 ON cr.trigger_product_id = p1.id
                    JOIN products p2 ON cr.suggested_product_id = p2.id
                    LEFT JOIN sales s1 ON cr.trigger_product_id = s1.product_id 
                        AND s1.created_at BETWEEN ? AND ?
                    LEFT JOIN sales s2 ON cr.suggested_product_id = s2.product_id 
                        AND s2.customer_phone = s1.customer_phone
                        AND s2.created_at BETWEEN s1.created_at AND datetime(s1.created_at, '+7 days')
                    WHERE cr.active = 1
                    GROUP BY cr.id, cr.rule_name, p1.name, p2.name, cr.discount_percentage
                    ORDER BY conversion_rate DESC
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                rule_performance = [dict(row) for row in cursor.fetchall()]
                
                # Get overall combo statistics
                cursor.execute('''
                    SELECT 
                        COUNT(DISTINCT cr.id) as total_active_rules,
                        AVG(CASE WHEN rule_stats.conversion_rate > 0 THEN rule_stats.conversion_rate END) as avg_conversion_rate,
                        MAX(rule_stats.conversion_rate) as best_conversion_rate
                    FROM combo_rules cr
                    LEFT JOIN (
                        SELECT 
                            cr.id,
                            CASE 
                                WHEN COUNT(s1.id) > 0 THEN 
                                    (COUNT(s2.id) * 100.0) / COUNT(s1.id)
                                ELSE 0 
                            END as conversion_rate
                        FROM combo_rules cr
                        LEFT JOIN sales s1 ON cr.trigger_product_id = s1.product_id 
                            AND s1.created_at BETWEEN ? AND ?
                        LEFT JOIN sales s2 ON cr.suggested_product_id = s2.product_id 
                            AND s2.customer_phone = s1.customer_phone
                            AND s2.created_at BETWEEN s1.created_at AND datetime(s1.created_at, '+7 days')
                        WHERE cr.active = 1
                        GROUP BY cr.id
                    ) rule_stats ON cr.id = rule_stats.id
                    WHERE cr.active = 1
                ''', (start_date.isoformat(), end_date.isoformat()))
                
                overall_stats = dict(cursor.fetchone())
                
                return {
                    'rule_performance': rule_performance,
                    'overall_stats': overall_stats,
                    'analysis_period_days': days
                }
                
        except Exception as e:
            self.logger.error(f"Error analyzing combo performance: {e}")
            return {}
    
    def get_automatic_combo_suggestions(self) -> List[Dict[str, Any]]:
        """Generate automatic combo rule suggestions based on data analysis"""
        try:
            suggestions = []
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Find product pairs frequently bought together but without existing rules
                cursor.execute('''
                    SELECT 
                        s1.product_id as trigger_id,
                        s2.product_id as suggested_id,
                        p1.name as trigger_name,
                        p2.name as suggested_name,
                        p1.category as trigger_category,
                        p2.category as suggested_category,
                        COUNT(*) as co_purchase_frequency,
                        AVG(s2.total_amount) as avg_suggested_value
                    FROM sales s1
                    JOIN sales s2 ON s1.customer_phone = s2.customer_phone
                        AND s1.id != s2.id
                        AND s2.created_at BETWEEN s1.created_at AND datetime(s1.created_at, '+7 days')
                    JOIN products p1 ON s1.product_id = p1.id
                    JOIN products p2 ON s2.product_id = p2.id
                    WHERE s1.created_at >= datetime('now', '-90 days')
                    AND p1.active = 1 AND p2.active = 1
                    AND NOT EXISTS (
                        SELECT 1 FROM combo_rules cr 
                        WHERE cr.trigger_product_id = s1.product_id 
                        AND cr.suggested_product_id = s2.product_id
                    )
                    GROUP BY s1.product_id, s2.product_id, p1.name, p2.name, p1.category, p2.category
                    HAVING co_purchase_frequency >= 3
                    ORDER BY co_purchase_frequency DESC
                    LIMIT 10
                ''')
                
                for row in cursor.fetchall():
                    # Calculate suggested discount based on frequency
                    frequency = row['co_purchase_frequency']
                    suggested_discount = min(20, frequency * 2)  # Max 20% discount
                    
                    suggestion = {
                        'trigger_product_id': row['trigger_id'],
                        'suggested_product_id': row['suggested_id'],
                        'trigger_product_name': row['trigger_name'],
                        'suggested_product_name': row['suggested_name'],
                        'co_purchase_frequency': frequency,
                        'suggested_discount_percentage': suggested_discount,
                        'estimated_value': row['avg_suggested_value'],
                        'rule_name': f"{row['trigger_name']} + {row['suggested_name']} Combo",
                        'confidence': min(90, frequency * 10)  # Max 90% confidence
                    }
                    suggestions.append(suggestion)
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting automatic combo suggestions: {e}")
            return []
    
    def optimize_existing_rules(self) -> List[Dict[str, Any]]:
        """Analyze existing rules and suggest optimizations"""
        try:
            optimizations = []
            
            # Get performance data for existing rules
            performance_data = self.analyze_combo_performance(90)  # 90 days analysis
            
            for rule in performance_data.get('rule_performance', []):
                optimization = {'rule_id': rule['id'], 'suggestions': []}
                
                # Low conversion rate
                if rule['conversion_rate'] < 5:
                    optimization['suggestions'].append({
                        'type': 'increase_discount',
                        'current_discount': rule['discount_percentage'],
                        'suggested_discount': min(rule['discount_percentage'] + 5, 25),
                        'reason': 'Low conversion rate - consider increasing discount'
                    })
                
                # High conversion rate
                elif rule['conversion_rate'] > 30:
                    optimization['suggestions'].append({
                        'type': 'reduce_discount',
                        'current_discount': rule['discount_percentage'],
                        'suggested_discount': max(rule['discount_percentage'] - 2, 5),
                        'reason': 'High conversion rate - can reduce discount to improve margins'
                    })
                
                # No trigger sales
                if rule['trigger_sales'] == 0:
                    optimization['suggestions'].append({
                        'type': 'review_trigger',
                        'reason': 'No sales of trigger product - consider updating or removing rule'
                    })
                
                if optimization['suggestions']:
                    optimization.update({
                        'rule_name': rule['rule_name'],
                        'current_performance': rule['conversion_rate']
                    })
                    optimizations.append(optimization)
            
            return optimizations
            
        except Exception as e:
            self.logger.error(f"Error optimizing existing rules: {e}")
            return []
    
    def generate_combo_insights(self) -> List[str]:
        """Generate actionable insights about combo performance"""
        insights = []
        
        try:
            performance = self.analyze_combo_performance(30)
            auto_suggestions = self.get_automatic_combo_suggestions()
            
            if performance.get('overall_stats'):
                stats = performance['overall_stats']
                
                if stats['total_active_rules'] == 0:
                    insights.append("💡 You don't have any combo rules set up. Consider creating some to increase average order value.")
                elif stats['avg_conversion_rate'] and stats['avg_conversion_rate'] < 10:
                    insights.append("📈 Your combo rules have low conversion rates. Consider adjusting discounts or product pairings.")
                elif stats['avg_conversion_rate'] and stats['avg_conversion_rate'] > 20:
                    insights.append("🎯 Great combo performance! Your product pairings are working well.")
            
            if len(auto_suggestions) > 0:
                insights.append(f"🔍 Found {len(auto_suggestions)} potential new combo opportunities based on purchase patterns.")
            
            # Check for underperforming rules
            if performance.get('rule_performance'):
                underperforming = [r for r in performance['rule_performance'] if r['conversion_rate'] < 5]
                if underperforming:
                    insights.append(f"⚠️ {len(underperforming)} combo rules are underperforming. Consider reviewing or updating them.")
            
            if not insights:
                insights.append("📊 Combo performance is stable. Keep monitoring for optimization opportunities.")
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Error generating combo insights: {e}")
            return ["❌ Unable to generate combo insights due to data processing error."]
