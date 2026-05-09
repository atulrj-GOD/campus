from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path('', views.home, name='home'),
    path('home/', views.home, name='home_explicit'),
    path('about/', views.about, name='about'),
    path('learn-more/', views.learn_more, name='learn_more'),

    # AUTH
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    path('coordinator/change-password/', views.change_password, name='change_password'),

    # DASHBOARDS
    path('dashboard/', views.dashboard, name='dashboard'),  # ✅ ADD HERE
path('student/', views.student_dashboard, name='student_dashboard'),
    path('coordinator/', views.coordinator_dashboard, name='coordinator_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # EVENTS
    path('create-event/', views.create_event, name='create_event'),
    path('register-event/<int:event_id>/', views.register_event, name='register_event'),
    path('event-registrations/<int:event_id>/', views.event_registrations, name='event_registrations'),
    path('approve-registration/<int:registration_id>/', views.approve_event_registration, name='approve_event_registration'),

    # USER MANAGEMENT
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    path('add-coordinator/', views.add_coordinator, name='add_coordinator'),
    path('approve-student/<int:user_id>/', views.approve_student, name='approve_student'),
    path('freeze/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('delete/<int:user_id>/', views.delete_user, name='delete_user'),

    # COORDINATOR
    path('coordinator-approve/<int:user_id>/', views.approve_student_by_coordinator, name='coordinator_approve_student'),

    path('edit-event/<int:event_id>/', views.edit_event, name='edit_event'),
    path('delete-event/<int:event_id>/', views.delete_event, name='delete_event'),

    # CLUB SYSTEM
    path('clubs/', views.clubs, name='clubs'),
    path('join-club/<int:club_id>/', views.join_club, name='join_club'),
    path('approve-member/<int:id>/', views.approve_member, name='approve_member'),
    path('create-club/', views.create_club, name='create_club'),
    path('edit-club/<int:club_id>/', views.edit_club, name='edit_club'),
    path('delete-club/<int:club_id>/', views.delete_club, name='delete_club'),

    path('update-score/<int:event_id>/', views.update_live_score, name='update_live_score'),

    # GALLERY
    path('gallery/', views.gallery, name='gallery'),
    path('upload-photo/', views.upload_photo, name='upload_photo'),

    # CHAT
    path('club-chat/<int:club_id>/', views.club_chat, name='club_chat'),
    path('event-chat/<int:event_id>/', views.event_chat, name='event_chat'),
    path('delete-photo/<int:photo_id>/', views.delete_photo, name='delete_photo'),
    path('remove-member/<int:membership_id>/', views.remove_member, name='remove_member'),
    path('management/change-password/', views.admin_change_password, name='admin_change_password'),
    path('fixtures/<int:event_id>/', views.fixtures, name='fixtures'),
    path('reject-member/<int:id>/', views.reject_team_member, name='reject_team_member'),
    path('points-table/<int:event_id>/', views.points_table, name='points_table'),
    path('generate-fixtures/<int:event_id>/', views.generate_fixtures, name='generate_fixtures'),
path('approve-team-member/<int:id>/', views.approve_team_member, name='approve_team_member'),
path('generate-knockout/<int:event_id>/', views.generate_knockout, name='generate_knockout'),
path('manage-teams/<int:event_id>/', views.manage_teams, name='manage_teams'),
path('view-teams/<int:event_id>/', views.view_teams, name='view_teams'),
path('join-team/<int:team_id>/', views.join_team, name='join_team'),
path('update-match/<int:match_id>/', views.update_match, name='update_match'),
path('delete-team/<int:team_id>/', views.delete_team, name='delete_team'),
path('coordinator/add-news/', views.add_news, name='add_news'), 
path('event/<int:event_id>/toggle-leaderboard/', views.toggle_leaderboard, name='toggle_leaderboard'),
    path('event/<int:event_id>/manual-points/', views.admin_manual_points, name='admin_manual_points'),
    
    

path('event/<int:event_id>/finalize/', views.finalize_event, name='finalize_event'),
path('event/<int:event_id>/download-certificate/', views.download_certificate, name='download_certificate'),
path('coordinator/members/', views.member_registry, name='member_registry'),
path('match/<int:match_id>/start/', views.start_match, name='start_match'),
    path('match/<int:match_id>/update/', views.update_match, name='update_match'),

path('fixtures/<int:event_id>/', views.fixtures, name='fixture_hub'),
path('newsroom/delete/<int:news_id>/', views.delete_news, name='delete_news'),

path('match-records/', views.match_records, name='match_records'),
]







