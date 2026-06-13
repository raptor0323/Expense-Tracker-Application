
import os

file_path = r"c:\BNB\project\expense_project_download\expence\expenses\templates\expenses\edit_expense.html"

content = """{# Child template: Edit Expense - extends the project base layout #}
{% extends 'base.html' %}
{% load static %}

{% block content %}
{# Page-specific styles/scripts remain, base provides shell #}
<style>
  .form-input,
  .form-select,
  .form-textarea {
    width: 100%;
    border-width: 1px;
    border-radius: 0.25rem;
    padding-left: 0.75rem;
    padding-right: 0.75rem;
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
    font-size: 0.875rem;
  }
</style>

<main class="max-w-4xl mx-auto p-6 md:p-12" style="margin-top: 90px;">
  <div class="flex items-center justify-center mb-8">
    <h1 class="text-4xl font-extrabold text-blue-700 flex items-center gap-3">
      <svg class="w-8 h-8 text-purple-500" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round"
          d="M12 8c-1.657 0-3 1.343-3 3v1a3 3 0 006 0v-1c0-1.657-1.343-3-3-3z" />
      </svg>
      Edit Expense
    </h1>
  </div>

  <div class="">
    <div class="bg-white/80 p-8 rounded-3xl shadow-2xl border border-blue-100 max-w-3xl mx-auto">
      <form method="post" class="space-y-5">
        {% csrf_token %}
        <!-- Display non-field errors (e.g. mutual exclusion errors) -->
        {% if form.non_field_errors %}
        <div class="mb-4 p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg">
          {% for error in form.non_field_errors %}
          <p>{{ error }}</p>
          {% endfor %}
        </div>
        {% endif %}

        <!-- Render fields with nicer wrappers -->
        {% for field in form %}
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1">
            {{ field.label_tag }}
            {% if field.field.required %}
              <span class="text-red-500">*</span>
            {% endif %}
          </label>
          <div class="">{{ field }}</div>
          {% if field.help_text %}<p class="text-xs text-gray-500 mt-1">{{ field.help_text }}</p>{% endif %}
          {% for error in field.errors %}
          <p class="text-sm text-red-600 mt-1">{{ error }}</p>
          {% endfor %}
        </div>
        {% endfor %}

        <div class="flex items-center gap-3 pt-2">
          <button type="submit"
            class="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-full font-semibold shadow">Save
            Changes</button>
          <a href="{% url 'expense_list' %}"
            class="inline-block bg-gray-100 hover:bg-gray-200 text-gray-800 px-4 py-2 rounded-full">Cancel</a>
        </div>
      </form>
    </div>
  </div>
</main>
{% endblock %}
"""

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("File corrected successfully.")
