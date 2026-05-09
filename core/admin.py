from django.contrib import admin
from .models import User, Event, EventRegistration, Club, ClubMembership, Gallery, LiveScore

from django.contrib import admin
from .models import (
    User, Event, EventRegistration, 
    Club, ClubMembership, ClubMessage, 
    EventMessage, LiveScore, Gallery
)

# 1. Advanced User View
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'full_name', 'role', 'is_approved', 'department')
    list_filter = ('role', 'is_approved', 'department')
    search_fields = ('username', 'full_name', 'register_number')

# 2. Club & Membership
admin.site.register(Club)
admin.site.register(ClubMembership)

# 3. Events & Tickets
admin.site.register(Event)
admin.site.register(EventRegistration)

# 4. Communication & Media
admin.site.register(ClubMessage)
admin.site.register(EventMessage)
admin.site.register(Gallery)

# 5. Live Updates
admin.site.register(LiveScore)