from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True) 
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('student', 'Student'),
        ('coordinator', 'Coordinator'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_approved = models.BooleanField(default=False)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    register_number = models.CharField(max_length=50, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=150, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    year = models.IntegerField(null=True, blank=True)
    semester = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, null=True, blank=True)
    

class Event(models.Model):

    EVENT_TYPE = (
        ('sports', 'Sports'),
        ('arts', 'Arts'),
    )

    EVENT_MODE = (
        ('single', 'Single Match'),
        ('tournament', 'Tournament'),
    )

    # ✅ NEW (VERY IMPORTANT)
    TOURNAMENT_TYPE = (
        ('knockout', 'Knockout'),
        ('round_robin', 'Round Robin'),
    )

    club = models.ForeignKey('Club', on_delete=models.CASCADE, null=True, blank=True)

    title = models.CharField(max_length=200)
    description = models.TextField()
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE)

    event_mode = models.CharField(
        max_length=20,
        choices=EVENT_MODE,
        default='single'
    )

    # ✅ ADD THIS FIELD
    tournament_type = models.CharField(
        max_length=20,
        choices=TOURNAMENT_TYPE,
        null=True,
        blank=True
    )

    date = models.DateField()
    max_participants = models.IntegerField(default=10)

    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_leaderboard_visible = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} ({self.get_event_type_display()})"

    is_completed = models.BooleanField(default=False)

    
class EventRegistration(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    registered_at = models.DateTimeField(auto_now_add=True)

    approved = models.BooleanField(default=False)  # ✅ ADD THIS

    def __str__(self):
        return f"{self.student.username} - {self.event.title}"
class Club(models.Model):

    CLUB_TYPE = (
        ('sports', 'Sports'),
        ('arts', 'Arts'),
    )

    name = models.CharField(max_length=200)
    description = models.TextField()

    club_type = models.CharField(
        max_length=20,
        choices=CLUB_TYPE
    )

    coordinator = models.OneToOneField(
    User,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    limit_choices_to={'role': 'coordinator'}
)

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="clubs_created"
    )

    created_at = models.DateTimeField(auto_now_add=True)

class ClubMembership(models.Model):

    club = models.ForeignKey('Club', on_delete=models.CASCADE)

    student = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'student'}
                   )
  
    approved = models.BooleanField(default=False)

    joined_at = models.DateTimeField(auto_now_add=True)

    cooldown_until = models.DateTimeField(null=True, blank=True)

    

    def __str__(self):
        return f"{self.student.username} - {self.club.name}"   
class ClubMessage(models.Model):
    club = models.ForeignKey(Club, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_pinned = models.BooleanField(default=False)  # <--- Add this

    class Meta:
        ordering = ['sent_at']
class EventMessage(models.Model):

    event = models.ForeignKey(Event, on_delete=models.CASCADE)

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    message = models.TextField()

    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sent_at']
    

class LiveScore(models.Model):
    event = models.OneToOneField(Event, on_delete=models.CASCADE)

    team_a = models.CharField(max_length=100)
    team_b = models.CharField(max_length=100)

    score_a = models.CharField(max_length=50, default="0")
    score_b = models.CharField(max_length=50, default="0")

    status = models.CharField(max_length=20, default="LIVE")

    # ✅ ADD THIS
    is_finished = models.BooleanField(default=False)
    winner = models.CharField(max_length=100, blank=True, null=True)

    updated_at = models.DateTimeField(auto_now=True)
    


class Gallery(models.Model):

    title = models.CharField(max_length=200)

    image = models.ImageField(upload_to='gallery/')

    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    event = models.ForeignKey(   # ⭐ ADD THIS
        Event,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

class Result(models.Model):
    event = models.OneToOneField(Event, on_delete=models.CASCADE)

    winner = models.CharField(max_length=200)
    runner_up = models.CharField(max_length=200)

    result_note = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True) 

class News(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()

    image = models.ImageField(upload_to='news/', null=True, blank=True)

    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
class Team(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)

    name = models.CharField(max_length=100)

    captain = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    # ✅ ADD THIS (VERY IMPORTANT)
    max_players = models.IntegerField(default=11)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name





class TeamMember(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    approved = models.BooleanField(default=False)

    joined_at = models.DateTimeField(auto_now_add=True)  


from django.db import models

class Match(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)

    is_live = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)

    # ✅ NEW (IMPORTANT)
    is_deleted = models.BooleanField(default=False)

    team_a = models.ForeignKey(
        Team,
        related_name='matches_as_a',
        on_delete=models.CASCADE
    )

    team_b = models.ForeignKey(
        Team,
        related_name='matches_as_b',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    score_a = models.IntegerField(default=0)
    score_b = models.IntegerField(default=0)

    winner = models.ForeignKey(
        Team,
        related_name='matches_won',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    match_type = models.CharField(
        max_length=50,
        choices=(
            ('league', 'League'),
            ('semi', 'Semi Final'),
            ('final', 'Final'),
            ('performance', 'Solo Performance'),
            ('group_perf', 'Group Performance'),
            ('bye', 'Bye / Walkover'),
        ),
        default='league'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    extra_info = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        if self.team_b:
            return f"{self.team_a} vs {self.team_b} ({self.event.title})"
        return f"Performance: {self.team_a} ({self.event.title})"

class PointsTable(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    round_number = models.IntegerField(default=1)
    matches_played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)

    points = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.team.name} - {self.points}"


