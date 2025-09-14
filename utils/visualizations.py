import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime, timedelta
from collections import defaultdict

def generate_performance_chart(results):
    """Generate a performance chart for all users"""
    plt.figure(figsize=(10, 6))
    
    # Group results by user
    user_data = defaultdict(list)
    for result, username, category_name in results:
        user_data[username].append((result.taken_at, result.score/result.total_questions*100))
    
    # Plot each user's performance
    for username, data in user_data.items():
        # Sort by date
        data.sort(key=lambda x: x[0])
        dates = [d[0] for d in data]
        scores = [d[1] for d in data]
        
        plt.plot(dates, scores, marker='o', label=username, linewidth=2)
    
    plt.title('User Performance Over Time', fontsize=16, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Score (%)', fontsize=12)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Save plot to a bytes buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    plot_url = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()
    
    return plot_url

def generate_score_distribution(results):
    """Generate a score distribution chart"""
    plt.figure(figsize=(10, 6))
    
    # Calculate scores as percentages
    scores = []
    for result, username, category_name in results:
        scores.append(result.score/result.total_questions*100)
    
    # Create histogram
    plt.hist(scores, bins=10, edgecolor='black', alpha=0.7, color='skyblue')
    plt.title('Score Distribution', fontsize=16, fontweight='bold')
    plt.xlabel('Score (%)', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Save plot to a bytes buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100)
    buf.seek(0)
    plot_url = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()
    
    return plot_url

def generate_category_comparison(results):
    """Generate a category comparison chart"""
    plt.figure(figsize=(10, 6))
    
    # Calculate average scores by category
    category_scores = defaultdict(list)
    for result, username, category_name in results:
        category_scores[category_name].append(result.score/result.total_questions*100)
    
    categories = []
    avg_scores = []
    
    for category, scores in category_scores.items():
        categories.append(category)
        avg_scores.append(sum(scores) / len(scores))
    
    # Create bar chart
    plt.bar(categories, avg_scores, color='skyblue', alpha=0.7)
    plt.title('Average Score by Category', fontsize=16, fontweight='bold')
    plt.xlabel('Category', fontsize=12)
    plt.ylabel('Average Score (%)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    
    # Save plot to a bytes buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100)
    buf.seek(0)
    plot_url = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()
    
    return plot_url