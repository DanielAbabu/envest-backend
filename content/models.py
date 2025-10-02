from django.db import models

class Content(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=200)
    challenge = models.TextField()
    solution = models.TextField()
    impact = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    class Meta:
        db_table = 'content' 
