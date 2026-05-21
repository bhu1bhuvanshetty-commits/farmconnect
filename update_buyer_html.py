import re

with open('templates/buyer_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

replacement = """    <!-- Macro for Crop Card -->
    {% macro render_crop(crop, urgent=False) %}
    <div id="crop-card-{{ crop.id }}" class="bg-white rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300 border border-gray-100 group flex flex-col {{ 'border-red-300 bg-red-50' if urgent else '' }}">
        <div class="relative h-48 overflow-hidden bg-gray-100">
            {% if crop.image_path %}
                <img src="{{ url_for('static', filename=crop.image_path) }}" alt="{{ crop.name }}" class="w-full h-full object-cover group-hover:scale-110 transition duration-700">
            {% else %}
                <img src="https://images.unsplash.com/photo-1595841696677-647d7920ab3e?auto=format&fit=crop&w=600&q=80" alt="Placeholder" class="w-full h-full object-cover group-hover:scale-110 transition duration-700">
            {% endif %}
            <div class="absolute top-3 left-3 flex flex-col gap-2">
                {% if crop.quality_grade %}
                <span class="bg-white/95 backdrop-blur px-2.5 py-1 rounded-lg text-xs font-bold text-green-700 shadow-sm border border-green-100">
                    <i class="fa-solid fa-leaf mr-1"></i> Grade {{ crop.quality_grade }}
                </span>
                {% endif %}
                {% if urgent %}
                <span class="bg-red-500/90 backdrop-blur text-white px-2.5 py-1 rounded-lg text-xs font-bold shadow-sm animate-pulse">
                    <i class="fa-solid fa-clock mr-1"></i> Expiring Soon
                </span>
                {% elif crop.demand_level == 'High' %}
                <span class="bg-red-500/90 backdrop-blur text-white px-2.5 py-1 rounded-lg text-xs font-bold shadow-sm animate-pulse">
                    <i class="fa-solid fa-fire mr-1"></i> High Demand
                </span>
                {% endif %}
            </div>
        </div>
        
        <div class="p-5 flex-1 flex flex-col">
            <div class="flex justify-between items-start mb-2">
                <h4 class="text-xl font-bold text-gray-800 line-clamp-1" title="{{ crop.name }}">{{ crop.name }}</h4>
                <div class="text-xl font-black text-brand-600">₹{{ "%.2f"|format(crop.price) }}</div>
            </div>
            
            <div class="flex items-center gap-2 mb-4">
                <div class="w-8 h-8 rounded-full bg-brand-100 flex items-center justify-center text-brand-700 font-bold text-sm">
                    {{ crop.farmer.name[:1] }}
                </div>
                <div>
                    <div class="text-sm font-bold text-gray-700 leading-tight">{{ crop.farmer.name }}</div>
                </div>
            </div>

            <div class="space-y-2 text-sm text-gray-600 mb-4 bg-gray-50 p-3 rounded-xl">
                <div class="flex justify-between">
                    <span class="text-gray-500"><i class="fa-solid fa-weight-scale w-5"></i> Quantity</span>
                    <span class="font-semibold text-gray-800">{{ crop.quantity }}</span>
                </div>
                <div class="flex justify-between">
                    <span class="text-gray-500"><i class="fa-solid fa-location-dot w-5"></i> Location</span>
                    <span class="font-semibold text-gray-800 line-clamp-1">{{ crop.location }}</span>
                </div>
                {% if crop.valid_until %}
                <div class="flex justify-between text-red-500">
                    <span class="text-red-400"><i class="fa-solid fa-hourglass-end w-5"></i> Expires</span>
                    <span class="font-bold">{{ crop.valid_until.strftime('%b %d') }}</span>
                </div>
                {% endif %}
            </div>

            <div class="mt-auto"></div>

            <div class="flex gap-2 mb-4">
                <button type="button" class="flex-1 text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 py-1.5 rounded-lg transition font-medium flex justify-center items-center gap-1" onclick="speakCropDetails('{{ crop.name }}', '{{ crop.price }}', '{{ crop.quantity }}', '{{ crop.location }}', '{{ crop.farmer.name }}', 'en-IN')">
                    <i class="fa-solid fa-volume-high"></i> EN
                </button>
            </div>

            <a href="tel:{{ crop.contact_number }}" class="w-full block text-center bg-green-500 hover:bg-green-600 text-white font-bold py-3 px-4 rounded-xl shadow transition hover:shadow-lg mb-2">
                <i class="fa-solid fa-phone mr-1"></i> Contact Seller
            </a>

            {% if urgent %}
            <button type="button" onclick="hideCrop('{{ crop.id }}')" class="w-full block text-center bg-gray-100 hover:bg-gray-200 text-gray-600 font-bold py-2 px-4 rounded-xl transition text-sm">
                <i class="fa-solid fa-eye-slash mr-1"></i> Not Interested
            </button>
            {% endif %}
        </div>
    </div>
    {% endmacro %}

    <!-- Marketplace Sections -->
    {% if crops %}
        {% set waste_crops = [] %}
        {% set urgent_crops = [] %}
        {% set normal_crops = [] %}
        
        {% for crop in crops %}
            {% if crop.is_waste %}
                {% set _ = waste_crops.append(crop) %}
            {% elif crop.valid_until and (crop.valid_until - now).days < 3 %}
                {% set _ = urgent_crops.append(crop) %}
            {% else %}
                {% set _ = normal_crops.append(crop) %}
            {% endif %}
        {% endfor %}

        <!-- Urgent Sales Section -->
        {% if urgent_crops %}
        <div class="mb-12">
            <h3 class="text-2xl font-bold text-red-600 mb-6 flex items-center"><i class="fa-solid fa-bolt mr-2"></i> Urgent Sales (Expiring Soon)</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {% for crop in urgent_crops %}
                    {{ render_crop(crop, urgent=True) }}
                {% endfor %}
            </div>
        </div>
        {% endif %}

        <!-- Regular Marketplace Section -->
        {% if normal_crops %}
        <div class="mb-12">
            <h3 class="text-2xl font-bold text-gray-800 mb-6 flex items-center"><i class="fa-solid fa-basket-shopping mr-2"></i> Fresh Produce</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {% for crop in normal_crops %}
                    {{ render_crop(crop) }}
                {% endfor %}
            </div>
        </div>
        {% endif %}

        <!-- Waste & Cattle Feed Section -->
        {% if waste_crops %}
        <div class="mb-12 bg-orange-50 border border-orange-200 rounded-3xl p-6">
            <h3 class="text-2xl font-bold text-orange-800 mb-2 flex items-center"><i class="fa-solid fa-recycle mr-2"></i> Agricultural Waste & Cattle Feed</h3>
            <p class="text-orange-600 mb-6">Discounted crops suitable for cattle feed, compost, or biogas.</p>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {% for crop in waste_crops %}
                    {{ render_crop(crop) }}
                {% endfor %}
            </div>
        </div>
        {% endif %}

    {% else %}
    <div class="bg-white/50 backdrop-blur border border-dashed border-gray-300 rounded-3xl text-center py-20 mt-8">
        <div class="w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <i class="fa-solid fa-magnifying-glass text-4xl text-gray-400"></i>
        </div>
        <h3 class="text-2xl font-bold text-gray-700">No crops found</h3>
        <p class="text-gray-500 mt-2 max-w-md mx-auto">We couldn't find any produce matching your criteria. Try clearing your filters or check back later.</p>
        <a href="{{ url_for('buyer.dashboard') }}" class="inline-block mt-6 px-6 py-2 bg-brand-100 text-brand-700 font-bold rounded-lg hover:bg-brand-200 transition">Clear Search</a>
    </div>
    {% endif %}

</div>

<script>
function hideCrop(id) {
    document.getElementById('crop-card-' + id).style.display = 'none';
}
"""

start_idx = content.find("    <!-- Marketplace Grid -->")
end_idx = content.find("</div>", start_idx) + 6

new_content = content[:start_idx] + replacement + content[end_idx:]

with open('templates/buyer_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Done")
