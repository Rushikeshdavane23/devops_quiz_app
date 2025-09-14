// Chart initialization and management
class QuizCharts {
    static initPerformanceChart(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        return new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: data.datasets
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: true,
                        text: 'Performance Over Time'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        title: {
                            display: true,
                            text: 'Score (%)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Date'
                        }
                    }
                }
            }
        });
    }
    
    static initScoreDistributionChart(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        return new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Number of Attempts',
                    data: data.values,
                    backgroundColor: 'rgba(67, 97, 238, 0.5)',
                    borderColor: 'rgba(67, 97, 238, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    },
                    title: {
                        display: true,
                        text: 'Score Distribution'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Number of Attempts'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Score Range (%)'
                        }
                    }
                }
            }
        });
    }
    
    static initCategoryComparisonChart(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        return new Chart(ctx, {
            type: 'radar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Average Score',
                    data: data.values,
                    backgroundColor: 'rgba(67, 97, 238, 0.2)',
                    borderColor: 'rgba(67, 97, 238, 1)',
                    borderWidth: 2,
                    pointBackgroundColor: 'rgba(67, 97, 238, 1)'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Performance by Category'
                    }
                },
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            stepSize: 20
                        }
                    }
                }
            }
        });
    }
}

// Initialize charts when document is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on analytics page
    if (document.getElementById('performanceChart')) {
        // This would typically be populated with data from the server
        // For now, we'll use sample data
        const performanceData = {
            labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            datasets: [{
                label: 'Your Performance',
                data: [65, 75, 80, 85, 78, 90],
                borderColor: 'rgba(67, 97, 238, 1)',
                backgroundColor: 'rgba(67, 97, 238, 0.1)',
                tension: 0.3,
                fill: true
            }]
        };
        
        QuizCharts.initPerformanceChart('performanceChart', performanceData);
    }
    
    if (document.getElementById('scoreDistributionChart')) {
        const distributionData = {
            labels: ['0-20', '21-40', '41-60', '61-80', '81-100'],
            values: [5, 10, 15, 25, 45]
        };
        
        QuizCharts.initScoreDistributionChart('scoreDistributionChart', distributionData);
    }
    
    if (document.getElementById('categoryComparisonChart')) {
        const categoryData = {
            labels: ['Git', 'Docker', 'Kubernetes', 'CI/CD', 'Linux', 'Networking'],
            values: [85, 75, 65, 80, 70, 60]
        };
        
        QuizCharts.initCategoryComparisonChart('categoryComparisonChart', categoryData);
    }
});