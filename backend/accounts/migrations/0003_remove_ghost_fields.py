"""
Remove columns that were added directly to the DB without a migration
(current_streak, longest_streak, total_focus_minutes, last_completed_date).
These columns have NOT NULL constraints with no defaults, causing IntegrityError
on every INSERT (registration / user creation).

Strategy:
  1. SeparateDatabaseAndState lets us tell Django's migration state that these
     fields exist, without touching the actual DB (they already exist there).
  2. Then RemoveField drops them from both state and DB cleanly.
"""

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_alter_user_username"),
    ]

    operations = [
        # Step 1: sync Django's internal state with the real DB schema
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AddField(
                    model_name="user",
                    name="current_streak",
                    field=models.IntegerField(default=0),
                ),
                migrations.AddField(
                    model_name="user",
                    name="longest_streak",
                    field=models.IntegerField(default=0),
                ),
                migrations.AddField(
                    model_name="user",
                    name="total_focus_minutes",
                    field=models.FloatField(default=0.0),
                ),
                migrations.AddField(
                    model_name="user",
                    name="last_completed_date",
                    field=models.DateField(blank=True, null=True),
                ),
            ],
            database_operations=[],  # columns already exist in DB, skip
        ),
        # Step 2: remove them from both state and DB
        migrations.RemoveField(model_name="user", name="current_streak"),
        migrations.RemoveField(model_name="user", name="longest_streak"),
        migrations.RemoveField(model_name="user", name="total_focus_minutes"),
        migrations.RemoveField(model_name="user", name="last_completed_date"),
    ]
