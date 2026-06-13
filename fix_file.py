
import os
content = """{% extends 'base.html' %}
{% load static %}

{% block title %}Transfer History{% endblock %}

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
            <h1 class="text-3xl font-bold text-gray-800">Transfer History</h1>
            <p class="text-gray-500">Log of funds transferred to accounts</p>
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
                    class="border rounded-md px-3 py-2 w-32 focus:ring-2 focus:ring-gray-500 outline-none">
                    <option value="">All</option>
                    {% for y in years %}
                    <option value="{{ y }}" {% if y == selected_year %}selected{% endif %}>{{ y }}</option>
                    {% endfor %}
                </select>
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
                <input type="date" name="start_date" value="{{ request.GET.start_date }}"
                    class="border rounded-md px-3 py-2">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">End Date</label>
                <input type="date" name="end_date" value="{{ request.GET.end_date }}"
                    class="border rounded-md px-3 py-2">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">Target Account</label>
                <select name="account" class="border rounded-md px-3 py-2 w-40">
                    <option value="">All Accounts</option>
                    {% for acc in accounts %}
                    <option value="{{ acc.id }}" {% if acc.id == selected_account_id %}selected{% endif %}>{{ acc.name }}
                    </option>
                    {% endfor %}
                </select>
            </div>
            <button type="submit"
                class="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-md font-semibold transition">
                Filter
            </button>
            <a href="{% url 'transfer_history_report' %}" class="text-gray-500 hover:text-gray-700 px-3 py-2">Reset</a>
        </form>
    </div>

    <!-- Table -->
    <div class="bg-white rounded-2xl shadow-lg overflow-hidden">
        <div class="overflow-x-auto">
            <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50">
                    <tr>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date
                        </th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">To
                            Account</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Description</th>
                        <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Amount</th>
                    </tr>
                </thead>
                <tbody class="bg-white divide-y divide-gray-200">
                    {% for t in transfers %}
                    <tr class="hover:bg-gray-50 transition">
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600">{{ t.created_at|date:"d M Y, H:i" }}</td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="bg-indigo-100 text-indigo-800 px-2 py-1 rounded-full text-xs font-semibold">{{ t.account.name }}</span>
                        </td>
                        <td class="px-6 py-4 text-sm text-gray-600">{{ t.description|default:"-" }}</td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-right font-bold text-gray-800">₹{{ t.amount|floatformat:2 }}</td>
                    </tr>
                    {% empty %}
                    <tr>
                        <td colspan="4" class="px-6 py-10 text-center text-gray-500">No transfer records found.</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>

<script>
    function triggerExport(type) {
        const urlParams = new URLSearchParams(window.location.search);
        urlParams.set('export', type);
        window.location.search = urlParams.toString();
    }
</script>
{% endblock %}"""

path = r"c:\BNB\project\expense_project_download\expence\expenses\templates\expenses\reports\transfer_history_report.html"
with open(path, "w", encoding="utf-8") as f:
    f.write(content)
print("Wrote file:", path)
