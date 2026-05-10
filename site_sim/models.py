"""SQLAlchemy models for Papers with Code mock site."""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# Association tables
paper_methods = db.Table(
    'paper_methods',
    db.Column('paper_id', db.Integer, db.ForeignKey('paper.id'), primary_key=True),
    db.Column('method_id', db.Integer, db.ForeignKey('method.id'), primary_key=True),
)

paper_tasks = db.Table(
    'paper_tasks',
    db.Column('paper_id', db.Integer, db.ForeignKey('paper.id'), primary_key=True),
    db.Column('task_id', db.Integer, db.ForeignKey('task.id'), primary_key=True),
)

paper_datasets = db.Table(
    'paper_datasets',
    db.Column('paper_id', db.Integer, db.ForeignKey('paper.id'), primary_key=True),
    db.Column('dataset_id', db.Integer, db.ForeignKey('dataset.id'), primary_key=True),
)

task_datasets = db.Table(
    'task_datasets',
    db.Column('task_id', db.Integer, db.ForeignKey('task.id'), primary_key=True),
    db.Column('dataset_id', db.Integer, db.ForeignKey('dataset.id'), primary_key=True),
)


class Paper(db.Model):
    """Research paper model."""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    abstract = db.Column(db.Text, nullable=False)
    authors = db.Column(db.String(1000), nullable=False)
    arxiv_id = db.Column(db.String(20), unique=True, nullable=False)
    published_date = db.Column(db.Date, nullable=False)
    stars = db.Column(db.Integer, default=0)
    area = db.Column(db.String(100), nullable=False)
    pdf_url = db.Column(db.String(500))

    # Relationships
    methods = db.relationship('Method', secondary=paper_methods, backref='papers')
    tasks = db.relationship('Task', secondary=paper_tasks, backref='papers')
    datasets = db.relationship('Dataset', secondary=paper_datasets, backref='papers')
    results = db.relationship('Result', backref='paper', lazy='dynamic')
    code_implementations = db.relationship('CodeImplementation', backref='paper', lazy='dynamic')
    comments = db.relationship('Comment', backref='paper', lazy='dynamic', order_by='Comment.created_at.desc()')

    def __repr__(self):
        return f'<Paper {self.arxiv_id}: {self.title}>'


class Method(db.Model):
    """ML method/technique model."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    full_name = db.Column(db.String(500))
    description = db.Column(db.Text)
    category = db.Column(db.String(100), nullable=False)
    paper_id = db.Column(db.Integer, db.ForeignKey('paper.id'), nullable=True)

    # Relationship to the introducing paper
    introduced_in = db.relationship('Paper', foreign_keys=[paper_id], backref='introduced_methods')

    def __repr__(self):
        return f'<Method {self.name}>'


class Dataset(db.Model):
    """Dataset model."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    num_papers = db.Column(db.Integer, default=0)
    area = db.Column(db.String(100), nullable=False)
    homepage_url = db.Column(db.String(500))
    num_benchmarks = db.Column(db.Integer, default=0)

    # Relationships
    results = db.relationship('Result', backref='dataset', lazy='dynamic')
    tasks = db.relationship('Task', secondary=task_datasets, backref='datasets')

    def __repr__(self):
        return f'<Dataset {self.name}>'


class Task(db.Model):
    """ML task model."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    area = db.Column(db.String(100), nullable=False)
    num_papers = db.Column(db.Integer, default=0)
    num_benchmarks = db.Column(db.Integer, default=0)

    # Relationships
    results = db.relationship('Result', backref='task', lazy='dynamic')

    def __repr__(self):
        return f'<Task {self.name}>'


class Result(db.Model):
    """Benchmark result model."""
    id = db.Column(db.Integer, primary_key=True)
    paper_id = db.Column(db.Integer, db.ForeignKey('paper.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    dataset_id = db.Column(db.Integer, db.ForeignKey('dataset.id'), nullable=False)
    model_name = db.Column(db.String(200), nullable=False)
    metric_name = db.Column(db.String(100), nullable=False)
    metric_value = db.Column(db.Float, nullable=False)
    rank = db.Column(db.Integer)
    is_sota = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Result {self.model_name} on {self.dataset_id}: {self.metric_value}>'


class CodeImplementation(db.Model):
    """Code implementation link model."""
    id = db.Column(db.Integer, primary_key=True)
    paper_id = db.Column(db.Integer, db.ForeignKey('paper.id'), nullable=False)
    framework = db.Column(db.String(50), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    stars = db.Column(db.Integer, default=0)
    official = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Code {self.framework} for paper {self.paper_id}>'


class Library(db.Model):
    """ML library model."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    url = db.Column(db.String(500))
    num_papers = db.Column(db.Integer, default=0)
    language = db.Column(db.String(50))

    def __repr__(self):
        return f'<Library {self.name}>'


class Comment(db.Model):
    """Comment on a paper."""
    id = db.Column(db.Integer, primary_key=True)
    paper_id = db.Column(db.Integer, db.ForeignKey('paper.id'), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Comment by {self.user_name} on paper {self.paper_id}>'
