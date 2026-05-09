from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .models import User, Event, EventRegistration
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from .models import Club, ClubMembership

# ================= ROLE DECORATOR =================

from functools import wraps
from django.shortcuts import redirect

def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            # First check login
            if not request.user.is_authenticated:
                return redirect('login')

            # Superuser allowed
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # Role match
            if request.user.role == role:
                return view_func(request, *args, **kwargs)

            return HttpResponse("Access Denied ❌")

        return wrapper
    return decorator


# ================= HOME =================


# ================= REGISTER =================

from django.core.mail import send_mail
from django.conf import settings

def register(request):
    if request.method == "POST":
        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        register_number = request.POST.get('register_number')
        department = request.POST.get('department')
        year = request.POST.get('year')
        semester = request.POST.get('semester')
        gender = request.POST.get('gender')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        profile_picture = request.FILES.get('profile_picture')

        if password != confirm_password:
            return render(request, 'register.html', {'error': 'Passwords do not match'})

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists'})

        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Email already exists'})

        if User.objects.filter(register_number=register_number).exists():
            return render(request, 'register.html', {'error': 'Register number already exists'})

        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='student',
            full_name=full_name,
            register_number=register_number,
            department=department,
            year=year,
            semester=semester,
            gender=gender,
            profile_picture=profile_picture,
            is_approved=False
        )

        # You can comment this temporarily if needed
        send_mail(
    subject="New Student Registration - Campus Arts & Sports",
    message=f"""
New Student Registration Request

Full Name: {full_name}
Username: {username}
Email: {email}
Register Number: {register_number}

Department: {department}
Year: {year}
Semester: {semester}
Gender: {gender}

The student is waiting for admin approval.

Login to the admin dashboard to approve the account.
""",
    from_email=settings.EMAIL_HOST_USER,
    recipient_list=[settings.EMAIL_HOST_USER],
    fail_silently=True,
)
        return redirect('login')

    return render(request, 'register.html')

# ================= LOGIN =================

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout

def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is None:
            return render(request, 'login.html', {'error': 'Invalid username or password'})

        if not user.is_active:
            return render(request, 'login.html', {'error': 'Your account has been frozen by admin.'})

        # Log the user in officially
        login(request, user)

        # Handle Role-Based Redirection
        if user.is_superuser or user.role == 'admin':
            return redirect('admin_dashboard')

        if user.role == 'student':
            if not user.is_approved:
                logout(request) # Clears session if not approved
                return render(request, 'login.html', {'error': 'Your account is waiting for admin approval.'})
            
            # ✅ FIX: Change 'student_portal' to 'student_dashboard'
            return redirect('student_dashboard')

        elif user.role == 'coordinator':
            return redirect('coordinator_dashboard')

    return render(request, 'login.html')

from .models import Event, LiveScore
from django.shortcuts import redirect, render

from .models import Event, LiveScore, Gallery
from django.shortcuts import render

from .models import Gallery, Event, LiveScore  # Import your models

from django.utils import timezone

from django.utils import timezone
from .models import Gallery, Event, Match, PointsTable

from django.shortcuts import render
from django.utils import timezone
from .models import Gallery, Event, LiveScore, Match, PointsTable

from django.shortcuts import render
from django.utils import timezone
from .models import Gallery, Event, LiveScore, PointsTable

def home(request):
    today = timezone.now().date()
    
    # 1. Fetch Latest News (Broadcasts)
    # We take the 3 most recent posts to display in the grid
    campus_news = News.objects.all().order_by('-created_at')[:3] 
    
    # 2. Existing Gallery logic
    gallery_images = Gallery.objects.all().order_by('-created_at')[:5]
    
    # 3. Upcoming Events
    upcoming_events = Event.objects.filter(date__gte=today, is_completed=False).order_by('date')[:6]
    
    # 4. LIVE SCORES (Fetching from Match model)
    live_scores = Match.objects.filter(
        is_live=True, 
        is_completed=False
    ).order_by('-created_at')[:6]

    # 5. Active Standings
    active_standings_events = Event.objects.filter(is_leaderboard_visible=True, is_completed=False)

    context = {
        'campus_news': campus_news, # ✅ Added this
        'gallery_images': gallery_images,
        'upcoming_events': upcoming_events,
        'live_scores': live_scores,
        'active_standings_events': active_standings_events,
    }
    return render(request, 'home.html', context)
# ================= STUDENT DASHBOARD =================
# ================= STUDENT DASHBOARD =================
from django.utils import timezone # 1. Import timezone

from django.utils import timezone

@login_required
@role_required('student')
def student_dashboard(request):
    now = timezone.now()
    user = request.user

    # 1. UPCOMING EVENTS
    events = Event.objects.filter(date__gte=now, is_completed=False).order_by('date')

    # 2. PERSONAL EVENT HUB (Registrations)
    registrations = EventRegistration.objects.filter(student=user).select_related('event')
    
    # IDs for ALL events user registered for (Pending or Approved)
    my_event_ids = registrations.values_list('event_id', flat=True)
    
    # IDs for ONLY events where admin has set approved=True
    approved_event_ids = registrations.filter(approved=True).values_list('event_id', flat=True)

    # 3. TEAM MEMBERSHIPS
    my_teams = TeamMember.objects.filter(student=user).select_related('team', 'team__event')
    my_team_ids = my_teams.values_list('team_id', flat=True)
    
    # 4. PERSONAL FIXTURES & RANKINGS (Rest of your existing logic)
    personal_matches = Match.objects.filter(
        Q(team_a_id__in=my_team_ids) | Q(team_b_id__in=my_team_ids),
        is_completed=False
    ).select_related('event', 'team_a', 'team_b').order_by('event__date')

    my_standings = PointsTable.objects.filter(
        event_id__in=my_event_ids
    ).select_related('team', 'event').order_by('event', '-points')

    clubs = Club.objects.all()
    my_club_membership = ClubMembership.objects.filter(
    student=user, 
    approved=True  # 🔥 Important: Only show if approved
).select_related('club').first()
    context = {
        'events': events,
        'registered_events': registrations,
        'my_event_ids': my_event_ids,
        'approved_event_ids': approved_event_ids, # Added this for the button logic
        'personal_matches': personal_matches,
        'my_standings': my_standings,
        'my_teams': my_teams,
        'clubs': clubs,
        'my_club': my_club_membership,
        'now': now,
    }
    return render(request, 'student_dashboard.html', context)
@login_required
@role_required('student')
def register_event(request, event_id):

    event = Event.objects.get(id=event_id)

    # Check if already registered
    if EventRegistration.objects.filter(
        student=request.user,
        event=event
    ).exists():
        messages.warning(request, "You have already registered for this event.")
        return redirect('student_dashboard')

    # Count current participants
    current_count = EventRegistration.objects.filter(
    event=event,
    approved=True
).count()

    # Check limit
    if current_count >= event.max_participants:
        messages.error(request, "Registration closed. Participant limit reached.")
        return redirect('student_dashboard')

    # Register student
    EventRegistration.objects.create(
        student=request.user,
        event=event
    )

    messages.success(request, "Successfully registered for the event!")

    return redirect('student_dashboard')


# ================= COORDINATOR DASHBOARD =================
@login_required
@role_required('coordinator')
def coordinator_dashboard(request):

    club = Club.objects.filter(coordinator=request.user).first()

    # 🔴 FIX: Handle no club
    if not club:
        return render(request, 'coordinator_dashboard.html', {
            'no_club': True
        })

    # Only events of this club
    events = Event.objects.filter(club=club)

    total_events = events.count()

    total_registrations = EventRegistration.objects.filter(
        event__club=club
    ).count()

    sports_events = events.filter(event_type='sports')
    arts_events = events.filter(event_type='arts')

    pending_members = ClubMembership.objects.filter(
        club=club,
        approved=False
    )

    members = ClubMembership.objects.filter(
        club=club,
        approved=True
    )

    context = {
        'club': club,
        'events': events,
        'total_events': total_events,
        'total_registrations': total_registrations,
        'sports_events': sports_events,
        'arts_events': arts_events,
        'pending_members': pending_members,
        'members': members,
        'no_club': False
    }

    return render(request, 'coordinator_dashboard.html', context)


# ================= CREATE EVENT =================

@login_required
@role_required('coordinator')
def create_event(request):

    club = Club.objects.filter(coordinator=request.user).first()

    if not club:
        return HttpResponse("You are not assigned to a club.")

    if request.method == "POST":

        title = request.POST.get('title')
        description = request.POST.get('description')
        event_type = request.POST.get('event_type')
        date = request.POST.get('date')
        max_participants = request.POST.get('max_participants')

        event_mode = request.POST.get('event_mode')
        tournament_type = request.POST.get('tournament_type')

        event = Event.objects.create(
            club=club,
            title=title,
            description=description,
            event_type=event_type,
            event_mode=event_mode,
            tournament_type=tournament_type if event_mode == 'tournament' else None,
            date=date,
            max_participants=max_participants,
            created_by=request.user
        )

        # ❌ NO MATCH CREATION HERE

        return redirect('manage_teams', event_id=event.id)

    return render(request, 'create_event.html', {'club': club})





# ================= ADMIN DASHBOARD =================

@login_required
@role_required('admin')
def admin_dashboard(request):
    users = User.objects.all()

    students = users.filter(role='student')
    coordinators = users.filter(role='coordinator')
    admins = users.filter(role='admin')

    context = {
        'students': students,
        'coordinators': coordinators,
        'admins': admins,
        'total_users': users.count(),
        'total_students': students.count(),
        'total_coordinators': coordinators.count(),
        'total_admins': admins.count(),
    }

    return render(request, 'admin_dashboard.html', context)



# ================= ADD COORDINATOR =================

from .models import Club

@login_required
@role_required('admin')
def add_coordinator(request):

    clubs = Club.objects.filter(coordinator__isnull=True)

    if request.method == "POST":

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        club_id = request.POST.get('club')

        coordinator = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='coordinator'
        )

        # Assign coordinator to club
        if club_id:
            club = Club.objects.get(id=club_id)
            club.coordinator = coordinator
            club.save()

        return redirect('admin_dashboard')

    return render(request, 'add_coordinator.html', {
        'clubs': clubs
    })

# ================= CHANGE PASSWORD =================

@login_required
@role_required('coordinator')
def change_password(request):
    if request.method == "POST":
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            return render(request, 'change_password.html', {'error': 'Passwords do not match'})

        request.user.password = make_password(new_password)
        request.user.save()

        return redirect('coordinator_dashboard')

    return render(request, 'change_password.html')


# ================= LOGOUT =================

@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

from django.core.mail import send_mail
from django.conf import settings



@login_required
@role_required('admin')
def approve_student(request, user_id):
    user = User.objects.get(id=user_id)

    if user.role == 'student' and not user.is_approved:
        user.is_approved = True
        user.save()

        # 🔥 Send approval email
        send_mail(
            subject='Account Approved - Campus Club',
            message=f'''
Hello {user.username},

Your account has been approved by the Admin.

You can now login and participate in Sports & Arts events.

Thank you,
Campus Sports & Arts Club
''',
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            fail_silently=False,
        )

        messages.success(request, "Student approved and email sent successfully.")

    return redirect('admin_dashboard')

from django.shortcuts import render

# ... your other existing views (login, register, etc.) ...

def about(request):
    return render(request, 'about.html')

def learn_more(request):
    return render(request, 'learn_more.html')
@login_required
@role_required('admin')
def toggle_user_status(request, user_id):
    user = User.objects.get(id=user_id)

    # Prevent admin from freezing themselves
    if user == request.user:
        return redirect('admin_dashboard')

    user.is_active = not user.is_active
    user.save()

    return redirect('admin_dashboard')
@login_required
@role_required('admin')
def delete_user(request, user_id):
    user = User.objects.get(id=user_id)

    # Prevent admin from deleting themselves
    if user != request.user:
        user.delete()

    return redirect('admin_dashboard')


@login_required
@role_required('coordinator')
def event_registrations(request, event_id):
    event = Event.objects.get(id=event_id, created_by=request.user)

    registrations = EventRegistration.objects.filter(
        event=event
    ).select_related('student')

    context = {
        'event': event,
        'registrations': registrations
    }

    return render(request, 'event_registrations.html', context)


@login_required
@role_required('coordinator')
def approve_student_by_coordinator(request, user_id):
    student = User.objects.get(id=user_id)

    if student.role == 'student':
        student.is_approved = True
        student.save()

    return redirect('coordinator_dashboard')    
@login_required
@role_required('coordinator')
def approve_event_registration(request, registration_id):
    registration = EventRegistration.objects.get(id=registration_id)

    registration.approved = True
    registration.save()

    return redirect('event_registrations', event_id=registration.event.id)
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash # CRITICAL
from django.contrib import messages

@login_required
@role_required('student')
def edit_profile(request):
    user = request.user

    if request.method == "POST":
        # 1. Update Basic Info + Register Number
        user.full_name = request.POST.get('full_name')
        user.email = request.POST.get('email')
        user.register_number = request.POST.get('register_number') # ADDED THIS LINE
        user.department = request.POST.get('department')
        user.year = request.POST.get('year')
        user.semester = request.POST.get('semester')
        user.gender = request.POST.get('gender')

        if request.FILES.get('profile_picture'):
            user.profile_picture = request.FILES.get('profile_picture')

        # 2. Handle Password Change
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password:
            if new_password == confirm_password:
                if len(new_password) >= 8:
                    user.set_password(new_password)
                    user.save()
                    update_session_auth_hash(request, user)
                    messages.success(request, 'Password updated successfully!')
                else:
                    messages.error(request, 'Password must be at least 8 characters.')
                    return render(request, 'edit_profile.html', {'user': user})
            else:
                messages.error(request, 'Passwords do not match.')
                return render(request, 'edit_profile.html', {'user': user})
        else:
            user.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('student_dashboard')

    return render(request, 'edit_profile.html', {
        'user': user
    })

from django.shortcuts import get_object_or_404

# ================= EDIT EVENT =================
@login_required
@role_required('coordinator')
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, created_by=request.user)
    
    if request.method == "POST":
        event.title = request.POST.get('title')
        event.description = request.POST.get('description')
        event.event_type = request.POST.get('event_type')
        event.date = request.POST.get('date')
        event.save()
        return redirect('coordinator_dashboard')

    return render(request, 'edit_event.html', {'event': event})

# ================= DELETE EVENT =================
@login_required
@role_required('coordinator')
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, created_by=request.user)
    event.delete()
    return redirect('coordinator_dashboard')



@login_required
def clubs(request):
    user = request.user
    
    if user.role == "coordinator":
        clubs = Club.objects.filter(coordinator=user)
    else:
        clubs = Club.objects.all()
        
        # Check if this student is already an approved member of ANY club
        # This is used to lock 'Join' buttons for other clubs
        is_already_member = ClubMembership.objects.filter(
            student=user, 
            approved=True
        ).exists()

        for club in clubs:
            membership = ClubMembership.objects.filter(
                club=club,
                student=user
            ).first()

            if membership:
                if membership.approved:
                    club.membership_status = "approved"
                else:
                    club.membership_status = "pending"
            else:
                club.membership_status = "none"

    return render(request, 'clubs.html', {
        'clubs': clubs,
        'role': user.role,
        'is_already_member': is_already_member if user.role == 'student' else False
    })



from django.utils import timezone
from datetime import timedelta

@login_required
@role_required('student')
def join_club(request, club_id):
    # 1. Fetch the target club
    club = get_object_or_404(Club, id=club_id)
    
    # 2. Check if the student has ANY existing record in ClubMembership
    # (This covers both 'Approved' members and 'Pending' requests)
    existing_membership = ClubMembership.objects.filter(student=request.user).first()

    if existing_membership:
        if existing_membership.club == club:
            messages.info(request, "System: You already have an active request for this hub.")
        else:
            # This is the "Lock": Student is already tied to another hub
            messages.error(request, f"Access Denied: You are already associated with {existing_membership.club.name}. Only one hub membership is permitted per student.")
        
        return redirect('clubs')

    # 3. Protocol: Create the membership if no prior record exists
    ClubMembership.objects.create(
        club=club,
        student=request.user,
        approved=False,
        joined_at=timezone.now()
    )

    messages.success(request, f"Protocol Initialized: Your request to join {club.name} has been sent for coordination.")
    return redirect('clubs')

@login_required
@role_required('coordinator')
def approve_member(request, id):

    membership = get_object_or_404(ClubMembership, id=id)

    # Only the assigned coordinator can approve
    if membership.club.coordinator != request.user:
        return HttpResponse("Access Denied")

    membership.approved = True
    membership.save()

    messages.success(request, "Student approved for club.")

    return redirect('coordinator_dashboard')



@login_required
@role_required('admin')
def create_club(request):
    # ✅ FIX: Changed 'managed_club' to 'club' based on your Error choices
    coordinators = User.objects.filter(role="coordinator", club__isnull=True)

    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        coordinator_id = request.POST.get('coordinator')
        club_type = request.POST.get('club_type')

        coordinator = None
        if coordinator_id:
            # We use the same 'club__isnull' logic here for safety
            if Club.objects.filter(coordinator_id=coordinator_id).exists():
                return render(request, 'create_club.html', {
                    'error': 'This coordinator was just assigned by another admin! ❌',
                    'coordinators': coordinators
                })
            coordinator = User.objects.get(id=coordinator_id)

        # ✅ CREATE CLUB
        Club.objects.create(
            name=name,
            description=description,
            club_type=club_type,
            coordinator=coordinator,
            created_by=request.user
        )
        return redirect('admin_dashboard')

    return render(request, 'create_club.html', {
        'coordinators': coordinators
    })
@login_required
def dashboard(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_dashboard')

    elif request.user.role == 'coordinator':
        return redirect('coordinator_dashboard')

    elif request.user.role == 'student':
        # ✅ FIX: Change this to 'student_dashboard' to match your urls.py
        return redirect('student_dashboard') 

    return redirect('home')

@login_required
@role_required('admin')
def delete_club(request, club_id):

    club = get_object_or_404(Club, id=club_id)

    club.delete()

    return redirect('admin_dashboard')
from django.shortcuts import get_object_or_404

from django.db.models import Q # Add this import at the top

@login_required
@role_required('admin')
def edit_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)
    
    # Filter: Show coordinators who have no club OR are the current coordinator for this club
    # Using 'club' as the related name (Django default is usually 'club_set' if not specified)
    coordinators = User.objects.filter(role='coordinator').filter(
        Q(club__isnull=True) | Q(club=club)
    ).distinct()

    if request.method == "POST":
        club.name = request.POST.get('name')
        description = request.POST.get('description')
        club.description = description if description else "No description provided"
        
        coordinator_id = request.POST.get('coordinator')

        if coordinator_id:
            # We don't need the 'existing' check anymore because the dropdown is already filtered
            club.coordinator = User.objects.get(id=coordinator_id)
        else:
            club.coordinator = None 

        club.save()
        return redirect('admin_dashboard')

    return render(request, 'edit_club.html', {
        'club': club,
        'coordinators': coordinators
    })
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse
from .models import Event, LiveScore

from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse
from django.contrib import messages

from .models import Match, LiveScore, PointsTable, Result


# ================= UPDATE LIVE SCORE =================
@login_required
@role_required('coordinator')
def update_live_score(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    if event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    score, created = LiveScore.objects.get_or_create(event=event)

    if request.method == "POST":

        # 🔥 SPORTS DATA
        score.team_a = request.POST.get('team_a')
        score.team_b = request.POST.get('team_b')
        score.score_a = request.POST.get('score_a')
        score.score_b = request.POST.get('score_b')

        score.status = request.POST.get('status') or "LIVE"

        # 🎨 ARTS DATA
        score.arts_status = request.POST.get('arts_status')
        score.arts_remarks = request.POST.get('arts_remarks')

        # ✅ FINISH MATCH
        if request.POST.get('finish') == "yes":
            score.is_finished = True
            score.winner = request.POST.get('winner')

        score.save()

        # ================= CONNECT TO MATCH =================
        if score.is_finished:

            # ✅ get next incomplete match
            match = Match.objects.filter(
                event=event,
                is_completed=False
            ).first()

            if match:

                match.score_a = int(score.score_a)
                match.score_b = int(score.score_b)
                match.is_completed = True

                # ✅ SET WINNER FIRST
                if match.score_a > match.score_b:
                    match.winner = match.team_a
                elif match.score_b > match.score_a:
                    match.winner = match.team_b
                else:
                    match.winner = None

                match.save()

                # ✅ UPDATE POINTS
                update_points(match)

                # ✅ CHECK TOURNAMENT RESULT
                check_tournament_completion(event)

        return redirect('coordinator_dashboard')

    return render(request, 'update_live_score.html', {
        'event': event,
        'score': score
    })


# ================= TOURNAMENT RESULT SYSTEM =================


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Gallery, Event

@login_required
@role_required('coordinator')
def upload_photo(request):

    events = Event.objects.all()
    photos = Gallery.objects.filter(uploaded_by=request.user).order_by('-id')  # ⭐ ADD THIS

    if request.method == "POST":
        upload_type = request.POST.get('upload_type')
        title = request.POST.get('title')
        image = request.FILES.get('image')

        if not title or not image:
            messages.error(request, "Title and image are required!")
            return redirect('upload_photo')

        if upload_type == "event_photo":
            event_id = request.POST.get('event')

            if not event_id:
                messages.error(request, "Please select an event!")
                return redirect('upload_photo')

            event = get_object_or_404(Event, id=event_id)

            Gallery.objects.create(
                title=title,
                image=image,
                event=event,
                club=event.club,
                uploaded_by=request.user
            )

        elif upload_type == "old_photo":

            Gallery.objects.create(
                title=title,
                image=image,
                event=None,
                club=request.user.club,
                uploaded_by=request.user
            )

        messages.success(request, "Photo uploaded successfully!")
        return redirect('upload_photo')  # ⭐ FIXED

    return render(request, 'upload_photo.html', {
        'events': events,
        'photos': photos   # ⭐ ADD THIS
    })

@login_required
def delete_photo(request, photo_id):

    photo = get_object_or_404(Gallery, id=photo_id)

    if photo.uploaded_by != request.user:
        messages.error(request, "You can only delete your own images!")
        return redirect('upload_photo')

    photo.image.delete()
    photo.delete()

    messages.success(request, "Photo deleted successfully!")
    return redirect('upload_photo')













def gallery(request):
    events = Event.objects.prefetch_related('gallery_set').all()

    # Change the key name to 'archive_photos'
    archive_photos = Gallery.objects.filter(event__isnull=True)

    return render(request, 'gallery.html', {
        'events': events,
        'archive_photos': archive_photos  # Match this to your {% for photo in archive_photos %}
    })

from .models import Club, ClubMessage
from django.shortcuts import get_object_or_404

@login_required
def club_chat(request, club_id):
    club = get_object_or_404(Club, id=club_id)
    
    # 1. Authority Check
    is_coordinator = (request.user == club.coordinator)
    is_member = ClubMembership.objects.filter(
        club=club, 
        student=request.user, 
        approved=True
    ).exists()

    if not (is_coordinator or is_member):
        messages.error(request, "Access Denied: You must be an approved member.")
        return redirect('clubs')

    # 2. Handle Actions (POST)
    if request.method == "POST":
        # Action: PIN Message (Coordinator only)
        if "pin_id" in request.POST and is_coordinator:
            msg = get_object_or_404(ClubMessage, id=request.POST.get('pin_id'), club=club)
            msg.is_pinned = not msg.is_pinned
            msg.save()
            return redirect('club_chat', club_id=club.id)

        # Action: DELETE Message (Coordinator only)
        if "delete_id" in request.POST and is_coordinator:
            msg = get_object_or_404(ClubMessage, id=request.POST.get('delete_id'), club=club)
            msg.delete()
            return redirect('club_chat', club_id=club.id)

        # Action: SEND New Message
        message_text = request.POST.get('message')
        if message_text:
            ClubMessage.objects.create(
                club=club,
                user=request.user,
                message=message_text
            )
            return redirect('club_chat', club_id=club.id)

    # 3. Retrieve Data
    chat_messages = ClubMessage.objects.filter(club=club).order_by('sent_at')
    pinned_messages = chat_messages.filter(is_pinned=True)

    return render(request, 'club_chat.html', {
        'club': club,
        'chat_messages': chat_messages,
        'pinned_messages': pinned_messages,
        'is_coordinator': is_coordinator
    })


from .models import Event, EventMessage
from django.shortcuts import get_object_or_404

@login_required
def event_chat(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    # Check if student registered
    registered = EventRegistration.objects.filter(
        event=event,
        student=request.user
    ).exists()

    # Coordinator who created event can also chat
    if request.user != event.created_by and not registered:
        messages.error(request, "You must register for the event to join chat.")
        return redirect('student_dashboard')

    messages_list = EventMessage.objects.filter(event=event)

    if request.method == "POST":

        message = request.POST.get('message')

        EventMessage.objects.create(
            event=event,
            user=request.user,
            message=message
        )

        return redirect('event_chat', event_id=event.id)

    return render(request, 'event_chat.html', {
        'event': event,
        'messages': messages_list
    })


@login_required
@role_required('coordinator')
def remove_member(request, membership_id):
    # 1. Get the membership record
    membership = get_object_or_404(ClubMembership, id=membership_id)
    club = membership.club

    # 2. Security Check: Is this the correct coordinator?
    if club.coordinator != request.user:
        messages.error(request, "Access Denied: You can only manage members of your own hub.")
        return redirect('coordinator_dashboard')

    # 3. Perform the "Ban/Delete" action
    student_name = membership.student.full_name or membership.student.username
    membership.delete()

    messages.success(request, f"Protocol Executed: {student_name} has been removed from {club.name}.")
    return redirect('coordinator_dashboard')
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages

@login_required
@role_required('admin')
def admin_change_password(request):
    if request.method == "POST":
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password == confirm_password:
            if len(new_password) >= 8:
                request.user.set_password(new_password)
                request.user.save()
                # Keeps the admin logged in after password change
                update_session_auth_hash(request, request.user)
                messages.success(request, "System Root Password Updated Successfully.")
                return redirect('admin_dashboard')
            else:
                messages.error(request, "Security Failure: Password must be at least 8 characters.")
        else:
            messages.error(request, "Sync Error: Passwords do not match.")
            
    return redirect('admin_dashboard')


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib import messages
from itertools import combinations

from .models import (
    News, Team, TeamMember,
    Match, PointsTable, Event
)

# ================= NEWS =================
@login_required
@role_required('coordinator')
def add_news(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        if not title or not description:
            messages.error(request, "Title and description required!")
            return redirect('add_news')

        News.objects.create(
            title=title,
            description=description,
            image=image,
            created_by=request.user
        )
        messages.success(request, "News added successfully!")
        return redirect('add_news') # Stay on page to see the new list

    # Fetch all news so the coordinator can manage them
    all_news = News.objects.all().order_by('-created_at')
    
    return render(request, 'add_news.html', {'all_news': all_news})

# ================= TEAM =================
@login_required
@role_required('coordinator')
def create_team(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    # 🔐 Only coordinator of that club
    if event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    if request.method == "POST":
        name = request.POST.get('name')

        if not name:
            messages.error(request, "Team name required!")
            return redirect('create_team', event_id=event.id)

        Team.objects.create(
            event=event,
            name=name
        )

        messages.success(request, "Team created successfully!")
        return redirect('coordinator_dashboard')

    return render(request, 'create_team.html', {'event': event})


# ================= JOIN TEAM =================
@login_required
@role_required('student')
def join_team(request, team_id):

    team = get_object_or_404(Team, id=team_id)

    # ❌ Already joined a team in this event
    if TeamMember.objects.filter(
        student=request.user,
        team__event=team.event
    ).exists():
        messages.error(request, "You already joined a team for this event!")
        return redirect('student_dashboard')

    # ❌ Check team capacity (IMPORTANT 🔥)
    approved_count = TeamMember.objects.filter(
        team=team,
        approved=True
    ).count()

    if approved_count >= team.max_players:
        messages.error(request, "This team is already full!")
        return redirect('student_dashboard')

    # ✅ Create join request
    TeamMember.objects.create(
        team=team,
        student=request.user,
        approved=False
    )

    messages.success(request, "Request sent! Waiting for approval.")
    return redirect('student_dashboard')


# ================= APPROVE TEAM MEMBER =================
@login_required
@role_required('coordinator')
def approve_team_member(request, id):

    member = get_object_or_404(TeamMember, id=id)

    if member.team.event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    member.approved = True
    member.save()

    messages.success(request, "Player approved!")

    # ✅ Redirect back to manage teams page
    return redirect('manage_teams', event_id=member.team.event.id)


# ================= UPDATE MATCH =================
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.http import HttpResponse
from itertools import combinations

from .models import (
    Match, Team, PointsTable, Result
)


# ================= UPDATE MATCH =================
@login_required
@role_required('coordinator')
def update_match(request, match_id):
    # Security: Ensure coordinator only manages their own club's matches
    match = get_object_or_404(
        Match,
        id=match_id,
        event__club__coordinator=request.user
    )

    if request.method == "POST":
        # 1. Capture scores safely (handle empty strings or missing fields)
        score_a = int(request.POST.get('score_a') or 0)
        score_b = int(request.POST.get('score_b') or 0)
        
        match.score_a = score_a
        match.score_b = score_b
        match.extra_info = request.POST.get('extra_info')

        # 2. Check if the "Finalize" switch was toggled
        if request.POST.get('is_finished') == 'on':
            
            if match.is_completed:
                messages.warning(request, "This match is already archived.")
                return redirect('fixtures', event_id=match.event.id)

            # Mark as finished and kill the Live status
            match.is_completed = True
            match.is_live = False 

            # 3. Winner Logic (Handles Draws & Solo Performances)
            if match.event.event_type == 'arts':
                # In Arts, usually the high score is the winner (Team A)
                # If there's no Team B, Team A is simply the winner by default
                match.winner = match.team_a
            else:
                if score_a > score_b:
                    match.winner = match.team_a
                elif score_b > score_a:
                    match.winner = match.team_b
                else:
                    match.winner = None # Draw

            match.save()

            # 4. Trigger Tournament Systems
            # These only run once when the match is finalized
            try:
                update_points(match)
                check_tournament_completion(match.event)
                messages.success(request, "Match finalized. Standings updated!")
            except Exception as e:
                messages.error(request, f"Score saved, but system update failed: {e}")

        else:
            # 5. Live Update Only (Match stays open)
            match.save()
            messages.info(request, f"Live Update: {match.team_a.name} score is now {score_a}")

        return redirect('fixtures', event_id=match.event.id)

    return render(request, 'update_match.html', {'match': match})
# ================= POINT SYSTEM =================
def update_points(match):
    # 1. ALWAYS UPDATE TEAM A (Works for both Sports and Arts)
    team_a_entry, _ = PointsTable.objects.get_or_create(
        event=match.event,
        team=match.team_a
    )

    # 2. SPORTS LOGIC (If Team B exists)
    if match.team_b:
        team_b_entry, _ = PointsTable.objects.get_or_create(
            event=match.event,
            team=match.team_b
        )

        team_a_entry.matches_played += 1
        team_b_entry.matches_played += 1

        if match.score_a > match.score_b:
            team_a_entry.wins += 1
            team_b_entry.losses += 1
            team_a_entry.points += 2
        elif match.score_b > match.score_a:
            team_b_entry.wins += 1
            team_a_entry.losses += 1
            team_b_entry.points += 2
        else:
            team_a_entry.draws += 1
            team_b_entry.draws += 1
            team_a_entry.points += 1
            team_b_entry.points += 1

        team_a_entry.save()
        team_b_entry.save()

    # 3. ARTS LOGIC (If it's a Solo/Group Item with no Team B)
    else:
        # In Arts, we use score_a as 'Marks'
        # You can store these marks in a new field in PointsTable 
        # or simply update the points for the leaderboard.
        team_a_entry.matches_played += 1
        team_a_entry.points = match.score_a  # Use the marks as the total points
        team_a_entry.save()


# ================= GENERATE MATCHES =================
def generate_matches(event):

    teams = Team.objects.filter(event=event)

    # ❌ Avoid duplicates
    if Match.objects.filter(event=event).exists():
        return

    for team1, team2 in combinations(teams, 2):
        Match.objects.create(
            event=event,
            team_a=team1,
            team_b=team2,
            match_type='league'
        )


# ================= CREATE SEMI FINALS =================
def create_knockout(event):

    top_teams = PointsTable.objects.filter(
        event=event
    ).order_by('-points')[:4]

    if top_teams.count() < 4:
        return

    Match.objects.create(
        event=event,
        team_a=top_teams[0].team,
        team_b=top_teams[3].team,
        match_type='semi'
    )

    Match.objects.create(
        event=event,
        team_a=top_teams[1].team,
        team_b=top_teams[2].team,
        match_type='semi'
    )


# ================= CHECK TOURNAMENT COMPLETION =================
def check_tournament_completion(event):

    matches = Match.objects.filter(event=event)

    # ================= SINGLE MATCH =================
    if event.event_mode == 'single':

        final_match = matches.first()

        if final_match and final_match.is_completed:
            Result.objects.update_or_create(
                event=event,
                defaults={
                    'winner': final_match.winner.name if final_match.winner else "Draw",
                    'runner_up': (
                        final_match.team_a.name
                        if final_match.winner == final_match.team_b
                        else final_match.team_b.name
                    )
                }
            )
            event.status = 'completed'
            event.save()

    # ================= ROUND ROBIN =================
    elif event.tournament_type == 'round_robin':

        if matches.filter(is_completed=False).exists():
            return

        top_teams = PointsTable.objects.filter(
            event=event
        ).order_by('-points')

        if top_teams.count() >= 2:
            Result.objects.update_or_create(
                event=event,
                defaults={
                    'winner': top_teams[0].team.name,
                    'runner_up': top_teams[1].team.name
                }
            )
            event.status = 'completed'
            event.save()

    # ================= KNOCKOUT =================
    elif event.tournament_type == 'knockout':

        # 🟡 Create final automatically
        semis = matches.filter(match_type='semi', is_completed=True)

        if semis.count() == 2:
            final_exists = matches.filter(match_type='final').exists()

            if not final_exists:
                Match.objects.create(
                    event=event,
                    team_a=semis[0].winner,
                    team_b=semis[1].winner,
                    match_type='final'
                )
                return

        # 🟢 Final completed → declare winner
        final_match = matches.filter(match_type='final', is_completed=True).first()

        if final_match:
            Result.objects.update_or_create(
                event=event,
                defaults={
                    'winner': final_match.winner.name,
                    'runner_up': (
                        final_match.team_a.name
                        if final_match.winner == final_match.team_b
                        else final_match.team_b.name
                    )
                }
            )
            event.status = 'completed'
            event.save()


# ================= POINT TABLE VIEW =================
from django.shortcuts import render, get_object_or_404
from .models import Event, PointsTable

def points_table(request, event_id):
    # 1. Fetch the actual event object
    event = get_object_or_404(Event, id=event_id)
    
    # 2. Get the standings for this specific event
    table = PointsTable.objects.filter(
        event=event
    ).order_by('-points')

    # 3. PASS BOTH 'table' AND 'event' TO THE TEMPLATE
    return render(request, 'points_table.html', {
        'table': table,
        'event': event  # <--- CRITICAL FIX
    })

# ================= FIXTURES =================
from django.shortcuts import render, get_object_or_404
from .models import Event, Match

# core/views.py

def fixtures(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    # Change 'round_number' to 'id' or '-created_at'
    matches = Match.objects.filter(event=event).order_by('id') 

    return render(request, 'fixtures.html', {
        'event': event,
        'matches': matches
    })

@login_required
@role_required('coordinator')
def generate_knockout(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    # 🔐 Security check
    if event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    create_knockout(event)

    return redirect('coordinator_dashboard')
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from itertools import combinations
from .models import Event, Team, Match, PointsTable

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
from itertools import combinations

@login_required
@role_required('coordinator')
def generate_fixtures(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # 🔐 Security Check
    if event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌", status=403)

    teams = Team.objects.filter(event=event)

    if not teams.exists():
        messages.error(request, "No teams/participants found! Please add them first.")
        return redirect('manage_teams', event_id=event.id)

    # Prevent duplicate generation
    if Match.objects.filter(event=event).exists():
        messages.warning(request, "Event grid has already been deployed.")
        return redirect('fixtures', event_id=event.id)

    # ================= 1. SINGLE MODE (Sports Match or Arts Solo) =================
    if event.event_mode == 'single':
        if event.event_type == 'sports':
            if teams.count() != 2:
                messages.error(request, "Single match mode requires exactly 2 teams.")
                return redirect('manage_teams', event_id=event.id)
            
            Match.objects.create(
                event=event,
                team_a=teams[0],
                team_b=teams[1],
                match_type='final'
            )
            messages.success(request, "Final Match Protocol Initialized.")
        else:
            # Arts Solo Item: Every registered student gets a performance slot
            for participant in teams:
                Match.objects.create(
                    event=event,
                    team_a=participant,
                    match_type='solo performance',
                    extra_info="Awaiting Stage Call"
                )
            messages.success(request, f"Generated {teams.count()} solo performance slots.")

    # ================= 2. GROUP ITEM (Arts Specific) =================
    elif event.event_mode == 'group':
        for group in teams:
            Match.objects.create(
                event=event,
                team_a=group,
                match_type='group performance',
                extra_info="Awaiting Stage Call"
            )
        messages.success(request, f"Generated {teams.count()} group performance slots.")

    # ================= 3. TOURNAMENT: ROUND ROBIN (Sports) =================
    elif event.event_mode == 'tournament' and event.tournament_type == 'round_robin':
        for t1, t2 in combinations(teams, 2):
            Match.objects.create(
                event=event,
                team_a=t1,
                team_b=t2,
                match_type='league'
            )
        
        # Initialize Points Table for all participating teams
        for team in teams:
            PointsTable.objects.get_or_create(event=event, team=team)
            
        messages.success(request, f"League fixtures generated for {teams.count()} teams.")

    # ================= 4. TOURNAMENT: KNOCKOUT (Sports) =================
    elif event.event_mode == 'tournament' and event.tournament_type == 'knockout':
        if teams.count() < 4:
            messages.error(request, "Knockout mode requires at least 4 teams for Semi-Finals.")
            return redirect('manage_teams', event_id=event.id)

        # Generate Semi-Finals
        Match.objects.create(
            event=event,
            team_a=teams[0],
            team_b=teams[3],
            match_type='semi'
        )
        Match.objects.create(
            event=event,
            team_a=teams[1],
            team_b=teams[2],
            match_type='semi'
        )
        messages.success(request, "Knockout Brackets Deployed.")

    return redirect('fixtures', event_id=event.id)

@login_required
@role_required('coordinator')
def manage_teams(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    if event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    if request.method == "POST":
        name = request.POST.get('name')
        max_players = request.POST.get('max_players')

        if name:
            Team.objects.create(
                event=event,
                name=name,
                max_players=max_players
            )

    teams = Team.objects.filter(event=event)

    team_data = []

    for team in teams:
        members = TeamMember.objects.filter(team=team)

        approved_count = members.filter(approved=True).count()

        team_data.append({
            'team': team,
            'members': members,
            'approved_count': approved_count
        })

    return render(request, 'manage_teams.html', {
        'event': event,
        'teams': team_data
    })
@login_required
@role_required('coordinator')
def delete_team(request, team_id):

    team = get_object_or_404(Team, id=team_id)

    # 🔐 Security check
    if team.event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    event_id = team.event.id  # store before delete

    team.delete()

    messages.success(request, "Team deleted successfully!")

    return redirect('manage_teams', event_id=event_id)

@login_required
@role_required('student')
def view_teams(request, event_id):

    teams = Team.objects.filter(event_id=event_id)

    team_data = []

    for team in teams:
        approved_count = TeamMember.objects.filter(
            team=team,
            approved=True
        ).count()

        team_data.append({
            'team': team,
            'approved_count': approved_count
        })

    # 🔥 ADD THIS PART
    membership = TeamMember.objects.filter(
        student=request.user,
        team__event_id=event_id
    ).first()

    user_team_id = membership.team.id if membership else None
    user_is_approved = membership.approved if membership else False

    return render(request, 'view_teams.html', {
        'team_data': team_data,
        'user_team_id': user_team_id,
        'user_is_approved': user_is_approved
    })


@login_required
@role_required('coordinator')
def reject_team_member(request, id):

    member = get_object_or_404(TeamMember, id=id)

    if member.team.event.club.coordinator != request.user:
        return HttpResponse("Access Denied ❌")

    member.delete()

    return redirect('manage_teams', event_id=member.team.event.id)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Event, PointsTable  # Ensure PointsTable is imported

@login_required
def toggle_leaderboard(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    # Check if user is the assigned coordinator or a staff member
    if request.user.role == 'coordinator' or request.user.is_staff:
        event.is_leaderboard_visible = not event.is_leaderboard_visible
        event.save()
        status = "published to Home" if event.is_leaderboard_visible else "hidden from students"
        messages.success(request, f"Standings {status}!")
    else:
        messages.error(request, "Unauthorized access.")
        
    return redirect('points_table', event_id=event.id)

@login_required
def admin_manual_points(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    # Filter standings for this event specifically
    standings = PointsTable.objects.filter(event=event).order_by('-points')

    if request.method == "POST":
        # Security Check
        if request.user.role != 'coordinator' and not request.user.is_staff:
            return HttpResponse("Unauthorized ❌", status=403)

        for entry in standings:
            # Capture inputs named 'points_TEAMID' from the form
            new_val = request.POST.get(f'points_{entry.team.id}')
            if new_val is not None:
                entry.points = int(new_val)
                entry.save()
        
        messages.success(request, "Official Marks Updated Successfully!")
        return redirect('points_table', event_id=event.id)

    return render(request, 'admin_manual_points.html', {
        'event': event, 
        'standings': standings
    })



@login_required
def finalize_event(request, event_id):
    # 1. Get the event
    event = get_object_or_404(Event, id=event_id)
    
    # 2. Security: Only allow the Coordinator or Admin to end it
    if request.user.role == 'coordinator' or request.user.is_staff:
        if request.method == 'POST':
            # 3. Flip the switch
            event.is_completed = True
            event.save()
            
            messages.success(request, f"Success! {event.title} has been officially closed and archived.")
        else:
            messages.error(request, "Invalid request method.")
    else:
        messages.error(request, "You do not have permission to finalize this event.")
        
    # 4. Redirect back to the standings
    return redirect('points_table', event_id=event.id)



from django.http import HttpResponse
from .utils import generate_certificate

from django.shortcuts import get_object_or_404, redirect
from .utils import generate_certificate
from .models import Event

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .utils import generate_certificate

def download_certificate(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    # 1. SMART NAME FETCHING
    # Try different ways to get the name
    if request.user.first_name and request.user.last_name:
        student_name = f"{request.user.first_name} {request.user.last_name}"
    elif request.user.first_name:
        student_name = request.user.first_name
    elif hasattr(request.user, 'full_name') and request.user.full_name:
        student_name = request.user.full_name
    else:
        # If all else fails, use the username (e.g., "atul_roby")
        student_name = request.user.username

    # 2. EVENT TITLE FETCHING
    event_title = event.title if event.title else "MBITS Event"

    # 3. TERMINAL DEBUG (Check your VS Code/CMD terminal for this!)
    print(f"--- GENERATING: '{student_name}' for '{event_title}' ---")

    # 4. GENERATE & REDIRECT
    try:
        cert_url = generate_certificate(
            student_name=student_name,
            event_title=event_title
        )
        return redirect(cert_url)
    except Exception as e:
        messages.error(request, f"Certificate Error: {e}")
        return redirect('student_dashboard')


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q  # ✅ Required for multi-field search
from .models import Club, ClubMembership

@login_required
def member_registry(request):
    # 1. Fetch the club where the current user is the coordinator
    club = get_object_or_404(Club, coordinator=request.user)
    
    # 2. Get the search query from the GET request
    query = request.GET.get('q', '')

    # 3. Start with all approved members
    members = ClubMembership.objects.filter(
        club=club, 
        approved=True
    ).select_related('student')

    # 4. If a search query exists, filter the results
    if query:
        members = members.filter(
            Q(student__full_name__icontains=query) |
            Q(student__register_number__icontains=query) |
            Q(student__department__icontains=query) |
            Q(student__username__icontains=query)
        )
    
    # 5. Apply sorting
    members = members.order_by('student__department', 'student__full_name')
    
    # 6. Render the page with the search_query so it stays in the input box
    return render(request, 'member_registry.html', {
        'club': club,
        'members': members,
        'search_query': query
    })


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Match

def start_match(request, match_id):
    if request.user.role != 'coordinator':
        return redirect('home')
        
    match = get_object_or_404(Match, id=match_id)
    match.is_live = True
    match.is_completed = False
    match.save()
    
    messages.success(request, f"Match started: {match.team_a} vs {match.team_b}")
    
    # FIX: Pass the event_id back to the fixture_hub redirect
    return redirect('fixture_hub', event_id=match.event.id)

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import News  # Use your actual News model name

@login_required
@role_required('coordinator')
def delete_news(request, news_id):
    news_item = get_object_or_404(News, id=news_id)
    
    if request.method == "POST":
        news_item.delete()
        messages.success(request, "Broadcast deleted successfully.")
        # ✅ FIX: Change 'newsroom' to 'add_news'
        return redirect('add_news') 

    # ✅ FIX: Change 'newsroom' to 'add_news' here too
    return redirect('add_news')
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):

            if not request.user.is_authenticated:
                return redirect('login')

            # ✅ Allow superuser ALWAYS
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # ✅ Check role
            if request.user.role in roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "You do not have permission to access this page.")
            return redirect('home')

        return _wrapped_view
    return decorator

@login_required
@role_required('admin', 'coordinator')
def match_records(request):
    # Change 'members' to 'teammember_set'
    completed_matches = Match.objects.filter(is_completed=True).select_related(
        'event', 'team_a', 'team_b'
    ).prefetch_related(
        'team_a__teammember_set__student', # ✅ Standard Django reverse name
        'team_b__teammember_set__student'
    ).order_by('-event__date')

    return render(request, 'match_records.html', {
        'matches': completed_matches,
        'now': timezone.now()
    })