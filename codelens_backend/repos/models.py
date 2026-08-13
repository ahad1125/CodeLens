from django.db import models

# Create your models here.


class Repository(models.Model):
    
    class Status(models.TextChoices):
        PENDING='pending'
        CLONING='cloning'
        PARSED='parsed'
        INDEXING='indexing'
        DONE='done'
        FAILED='failed'
        
    
    url=models.URLField()
    name=models.CharField(max_length=255)
    status=models.CharField(choices=Status.choices,default=Status.PENDING,max_length=25)
    last_indexed=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)    
    updated_at=models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    


class RepoFile(models.Model):
    repository=models.ForeignKey(Repository,on_delete=models.CASCADE,related_name='files')
    path=models.CharField(max_length=500)
    language=models.CharField(max_length=255)
    size=models.PositiveIntegerField()
    content=models.TextField()
    
    def __str__(self):
        return f'{self.repository.name} / {self.path}'

class IndexingJob(models.Model):
    
    class Status(models.TextChoices):
        QUEUED='queued'
        RUNNING='running'
        SUCCESS='success'
        FAILED='failed'
    
    
    repository=models.ForeignKey(Repository,on_delete=models.CASCADE,related_name='indexing_jobs')
    task_id=models.CharField(max_length=255,null=True,blank=True)

    status=models.CharField(choices=Status.choices,default=Status.QUEUED,max_length=25)

    progress=models.PositiveIntegerField(default=0)
    
    started_at=models.DateTimeField(null=True,blank=True)
    finished_at=models.DateTimeField(null=True,blank=True)
    
    
    def __str__(self):
        return f'{self.repository} - {self.task_id}'