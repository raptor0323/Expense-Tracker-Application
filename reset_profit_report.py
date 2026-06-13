
import os

path = r"c:\BNB\project\expense_project_download\expence\expenses\templates\expenses\reports\profit_report.html"

# The correct content with the fix on line 56
content = r"""{% extends 'base.html' %}
{% load static %}

{% block title %}Profit Summary Report{% endblock %}

{% block content %}
<div class="max-w-7xl mx-auto p-6" style="margin-top:20px;">
    <!-- Back Button -->
    <div class="mb-6">
        <a href="{% url 'reports_index' %}"
            class="flex items-center text-gray-500 hover:text-gray-700 transition-colors">
            <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Back to Reports
        </a>
    </div>

    <!-- Title & Controls -->
    <div class="flex flex-col md:flex-row justify-between items-center mb-8 gap-4">
        <div>
            <h1 class="text-3xl font-bold text-gray-800">Profit Summary</h1>
            <p class="text-gray-500">Financial performance overview</p>
        </div>
        <div class="flex gap-2">
            <button onclick="triggerExport('csv')"
                class="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-lg shadow flex items-center transition">
                <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z">
                    </path>
                </svg>
                CSV
            </button>
            <button onclick="triggerExport('excel')"
                class="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg shadow flex items-center transition">
                <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z">
                    </path>
                </svg>
                Excel
            </button>
        </div>
    </div>

    <!-- Filters -->
    <div class="bg-white rounded-xl shadow p-4 mb-8">
        <form method="get" class="flex flex-wrap gap-4 items-end">
            <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">Year</label>
                <select name="year"
                    class="border rounded-md px-3 py-2 w-32 focus:ring-2 focus:ring-green-500 outline-none">
                    <option value="">All Years</option>
                    {% for y in years %}
                    <option value="{{ y }}" {% if y == selected_year %}selected{% endif %}>{{ y }}</option>
                    {% endfor %}
                </select>
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
                <input type="date" name="start_date" value="{{ request.GET.start_date }}"
                    class="border rounded-md px-3 py-2 focus:ring-2 focus:ring-green-500 outline-none">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">End Date</label>
                <input type="date" name="end_date" value="{{ request.GET.end_date }}"
                    class="border rounded-md px-3 py-2 focus:ring-2 focus:ring-green-500 outline-none">
            </div>
            <button type="submit"
                class="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-md font-semibold transition">
                Filter
            </button>
            <a href="{% url 'profit_report' %}" class="text-gray-500 hover:text-gray-700 px-3 py-2">Reset</a>
        </form>
    </div>

    <!-- Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <!-- Revenue -->
        <div class="bg-white p-6 rounded-2xl shadow-lg border-l-4 border-green-500">
            <h3 class="text-gray-500 text-sm font-medium uppercase">Total Revenue</h3>
            <p class="text-3xl font-bold text-gray-800 mt-2">₹{{ total_revenue|floatformat:2 }}</p>
        </div>
        <!-- Expenses -->
        <div class="bg-white p-6 rounded-2xl shadow-lg border-l-4 border-red-500">
            <h3 class="text-gray-500 text-sm font-medium uppercase">Total Expenses</h3>
            <p class="text-3xl font-bold text-gray-800 mt-2">₹{{ total_expense|floatformat:2 }}</p>
        </div>
        <!-- Profit -->
        <div
            class="bg-white p-6 rounded-2xl shadow-lg border-l-4 {% if profit >= 0 %}border-teal-500{% else %}border-orange-500{% endif %}">
            <h3 class="text-gray-500 text-sm font-medium uppercase">Net Profit</h3>
            <p class="text-3xl font-bold {% if profit >= 0 %}text-teal-600{% else %}text-orange-600{% endif %} mt-2">
                ₹{{ profit|floatformat:2 }}
            </p>
        </div>
        <!-- Margin -->
        <div class="bg-white p-6 rounded-2xl shadow-lg border-l-4 border-blue-500">
            <h3 class="text-gray-500 text-sm font-medium uppercase">Profit Margin</h3>
            <p class="text-3xl font-bold text-blue-600 mt-2">{{ profit_percentage|floatformat:1 }}%</p>
        </div>
    </div>

    <!-- Charts -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
        <!-- Monthly Breakdown -->
        <div class="bg-white p-6 rounded-2xl shadow-lg relative h-96">
            <h3 class="text-lg font-bold text-gray-800 mb-4">Monthly Financial Overview</h3>
            <canvas id="monthlyChart"></canvas>
        </div>
        <!-- Trend -->
        <div class="bg-white p-6 rounded-2xl shadow-lg relative h-96">
            <h3 class="text-lg font-bold text-gray-800 mb-4">Profit Margin Trend</h3>
            <canvas id="trendChart"></canvas>
        </div>
    </div>

</div>

<!-- Chart.js -->
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<!-- Data for JS -->
{{ chart_labels|json_script:"chart_labels" }}
{{ chart_revenue|json_script:"chart_revenue" }}
{{ chart_expense|json_script:"chart_expense" }}
{{ chart_profit|json_script:"chart_profit" }}
{{ chart_margin|json_script:"chart_margin" }}

<script>
    // Export handler
    function triggerExport(type) {
        const urlParams = new URLSearchParams(window.location.search);
        urlParams.set('export', type);
        window.location.search = urlParams.toString();
    }

    // Chart Data
    const labels = JSON.parse(document.getElementById('chart_labels').textContent);
    const revenueData = JSON.parse(document.getElementById('chart_revenue').textContent);
    const expenseData = JSON.parse(document.getElementById('chart_expense').textContent);
    const profitData = JSON.parse(document.getElementById('chart_profit').textContent);
    const marginData = JSON.parse(document.getElementById('chart_margin').textContent);

    // 1. Monthly Bar Chart
    const ctx1 = document.getElementById('monthlyChart').getContext('2d');
    new Chart(ctx1, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Revenue',
                    data: revenueData,
                    backgroundColor: 'rgba(34, 197, 94, 0.6)',
                    borderColor: 'rgba(34, 197, 94, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Expense',
                    data: expenseData,
                    backgroundColor: 'rgba(239, 68, 68, 0.6)',
                    borderColor: 'rgba(239, 68, 68, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Profit',
                    data: profitData,
                    type: 'line',
                    borderColor: 'rgba(13, 148, 136, 1)',
                    borderWidth: 2,
                    tension: 0.3,
                    pointBackgroundColor: 'rgba(13, 148, 136, 1)'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: '#f3f4f6' } },
                x: { grid: { display: false } }
            }
        }
    });

    // 2. Trend Line Chart
    const ctx2 = document.getElementById('trendChart').getContext('2d');
    new Chart(ctx2, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Profit Margin (%)',
                data: marginData,
                borderColor: 'rgba(59, 130, 246, 1)',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    suggestedMax: 100,
                    title: { display: true, text: 'Percentage %' }
                }
            }
        }
    });
</script>
{% endblock %}"""

try:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Successfully wrote {len(content)} bytes to {path}")

    # Verify
    with open(path, 'r', encoding='utf-8') as f:
        read_content = f.read()
    
    target_str = "{% if y == selected_year %}"
    if target_str in read_content:
        print("VERIFICATION PASS: Found corrected string in file.")
    else:
        print("VERIFICATION FAIL: Corrected string NOT found in file.")
        # Find what IS there
        lines = read_content.splitlines()
        for i, line in enumerate(lines):
            if "selected_year" in line:
                print(f"Line {i+1}: {line.strip()}")

except Exception as e:
    print(f"ERROR: {e}")
