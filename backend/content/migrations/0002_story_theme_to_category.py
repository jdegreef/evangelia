from django.db import migrations, models


def evangelism_to_ministry(apps, schema_editor):
    Story = apps.get_model("content", "Story")
    Story.objects.filter(category="evangelism").update(category="ministry")


class Migration(migrations.Migration):
    """Stories become Testimonies: `theme` becomes `category`, and evangelism
    stories join "Ministry & mission". `year` becomes a number (for decades)."""

    dependencies = [("content", "0001_initial")]

    operations = [
        migrations.RenameField("story", "theme", "category"),
        migrations.RunPython(evangelism_to_ministry, migrations.RunPython.noop),
        migrations.RemoveField("story", "year"),
        migrations.AddField(
            "story",
            "year",
            models.PositiveSmallIntegerField(blank=True, null=True),
        ),
    ]
