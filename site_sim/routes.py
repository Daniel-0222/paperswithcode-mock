"""Flask routes for Papers with Code mock site."""

from flask import (
    Blueprint, render_template, request, abort, jsonify, session, redirect,
    url_for
)
from sqlalchemy import func

from .models import (
    db, Paper, Method, Dataset, Task, Result, CodeImplementation, Library,
    Comment, paper_methods, paper_tasks, paper_datasets, task_datasets
)

main_bp = Blueprint('main', __name__)

PER_PAGE = 20


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _paginate(query, page, per_page=PER_PAGE):
    """Return a dict with pagination metadata and items."""
    total = query.count()
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return {
        'items': items,
        'page': page,
        'total_pages': total_pages,
        'has_prev': page > 1,
        'has_next': page < total_pages,
        'total': total,
    }


def _slug_to_name(slug):
    """Convert a URL-friendly slug (hyphens) back to the stored name.

    Because names may contain mixed separators, we first try an exact match
    with the slug itself, then fall back to replacing hyphens with spaces.
    """
    return slug.replace('-', ' ')


def _name_to_slug(name):
    """Convert a name to a URL-friendly slug."""
    return name.replace(' ', '-')


# ---------------------------------------------------------------------------
# 1. Homepage
# ---------------------------------------------------------------------------

@main_bp.route('/')
def index():
    trending_papers = Paper.query.order_by(Paper.stars.desc()).limit(6).all()
    latest_papers = Paper.query.order_by(Paper.published_date.desc()).limit(6).all()
    popular_datasets = Dataset.query.order_by(Dataset.num_papers.desc()).limit(6).all()
    return render_template(
        'index.html',
        trending_papers=trending_papers,
        latest_papers=latest_papers,
        popular_datasets=popular_datasets,
    )


# ---------------------------------------------------------------------------
# 2. Papers list
# ---------------------------------------------------------------------------

@main_bp.route('/papers')
def papers():
    page = request.args.get('page', 1, type=int)
    area = request.args.get('area', '')
    sort = request.args.get('sort', 'trending')
    q = request.args.get('q', '')

    query = Paper.query

    if area:
        query = query.filter(Paper.area == area)
    if q:
        query = query.filter(
            Paper.title.ilike(f'%{q}%') | Paper.abstract.ilike(f'%{q}%')
        )

    if sort == 'latest':
        query = query.order_by(Paper.published_date.desc())
    elif sort == 'stars':
        query = query.order_by(Paper.stars.desc())
    else:  # trending (default)
        query = query.order_by(Paper.stars.desc(), Paper.published_date.desc())

    pagination = _paginate(query, page)

    areas = db.session.query(Paper.area).distinct().order_by(Paper.area).all()
    areas = [a[0] for a in areas]

    return render_template(
        'papers.html',
        papers=pagination['items'],
        page=pagination['page'],
        total_pages=pagination['total_pages'],
        has_prev=pagination['has_prev'],
        has_next=pagination['has_next'],
        total=pagination['total'],
        area=area,
        sort=sort,
        q=q,
        areas=areas,
    )


# ---------------------------------------------------------------------------
# 3. Paper detail
# ---------------------------------------------------------------------------

@main_bp.route('/paper/<arxiv_id>')
def paper_detail(arxiv_id):
    paper = Paper.query.filter_by(arxiv_id=arxiv_id).first_or_404()
    code_implementations = paper.code_implementations.order_by(
        CodeImplementation.stars.desc()
    ).all()
    results = paper.results.order_by(Result.rank.asc()).all()
    methods = paper.methods
    comments = paper.comments.all()

    starred_papers = session.get('starred_papers', [])
    is_starred = paper.id in starred_papers

    return render_template(
        'paper_detail.html',
        paper=paper,
        code_implementations=code_implementations,
        results=results,
        methods=methods,
        comments=comments,
        is_starred=is_starred,
    )


# ---------------------------------------------------------------------------
# 4. Methods list
# ---------------------------------------------------------------------------

@main_bp.route('/methods')
def methods():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    q = request.args.get('q', '')

    query = Method.query

    if category:
        query = query.filter(Method.category == category)
    if q:
        query = query.filter(
            Method.name.ilike(f'%{q}%') | Method.full_name.ilike(f'%{q}%')
        )

    query = query.order_by(Method.name.asc())
    pagination = _paginate(query, page)

    categories = db.session.query(Method.category).distinct().order_by(Method.category).all()
    categories = [c[0] for c in categories]

    return render_template(
        'methods.html',
        methods=pagination['items'],
        page=pagination['page'],
        total_pages=pagination['total_pages'],
        has_prev=pagination['has_prev'],
        has_next=pagination['has_next'],
        total=pagination['total'],
        category=category,
        q=q,
        categories=categories,
    )


# ---------------------------------------------------------------------------
# 5. Method detail
# ---------------------------------------------------------------------------

@main_bp.route('/method/<name>')
def method_detail(name):
    # Try exact match first, then slug-based lookup
    method = Method.query.filter_by(name=name).first()
    if method is None:
        readable = _slug_to_name(name)
        method = Method.query.filter(
            func.lower(Method.name) == func.lower(readable)
        ).first_or_404()

    papers_using = method.papers
    return render_template(
        'method_detail.html',
        method=method,
        papers=papers_using,
    )


# ---------------------------------------------------------------------------
# 6. Datasets list
# ---------------------------------------------------------------------------

@main_bp.route('/datasets')
def datasets():
    page = request.args.get('page', 1, type=int)
    area = request.args.get('area', '')
    q = request.args.get('q', '')

    query = Dataset.query

    if area:
        query = query.filter(Dataset.area == area)
    if q:
        query = query.filter(Dataset.name.ilike(f'%{q}%'))

    query = query.order_by(Dataset.num_papers.desc())
    pagination = _paginate(query, page)

    areas = db.session.query(Dataset.area).distinct().order_by(Dataset.area).all()
    areas = [a[0] for a in areas]

    return render_template(
        'datasets.html',
        datasets=pagination['items'],
        page=pagination['page'],
        total_pages=pagination['total_pages'],
        has_prev=pagination['has_prev'],
        has_next=pagination['has_next'],
        total=pagination['total'],
        area=area,
        q=q,
        areas=areas,
    )


# ---------------------------------------------------------------------------
# 7. Dataset detail
# ---------------------------------------------------------------------------

@main_bp.route('/dataset/<name>')
def dataset_detail(name):
    dataset = Dataset.query.filter_by(name=name).first()
    if dataset is None:
        readable = _slug_to_name(name)
        dataset = Dataset.query.filter(
            func.lower(Dataset.name) == func.lower(readable)
        ).first_or_404()

    results = dataset.results.order_by(Result.rank.asc()).all()
    return render_template(
        'dataset_detail.html',
        dataset=dataset,
        results=results,
    )


# ---------------------------------------------------------------------------
# 8. Tasks list (grouped by area)
# ---------------------------------------------------------------------------

@main_bp.route('/tasks')
def tasks():
    all_tasks = Task.query.order_by(Task.area, Task.name).all()
    grouped = {}
    for task in all_tasks:
        grouped.setdefault(task.area, []).append(task)
    return render_template('tasks.html', grouped_tasks=grouped)


# ---------------------------------------------------------------------------
# 9. Task detail
# ---------------------------------------------------------------------------

@main_bp.route('/task/<name>')
def task_detail(name):
    task = Task.query.filter_by(name=name).first()
    if task is None:
        readable = _slug_to_name(name)
        task = Task.query.filter(
            func.lower(Task.name) == func.lower(readable)
        ).first_or_404()

    sota_results = task.results.filter_by(is_sota=True).order_by(
        Result.metric_value.desc()
    ).all()
    related_papers = task.papers
    return render_template(
        'task_detail.html',
        task=task,
        sota_results=sota_results,
        related_papers=related_papers,
    )


# ---------------------------------------------------------------------------
# 10. SOTA overview
# ---------------------------------------------------------------------------

@main_bp.route('/sota')
def sota():
    # Best result per task (is_sota=True, pick top per task)
    best_results = (
        db.session.query(Result)
        .filter(Result.is_sota == True)
        .order_by(Result.task_id, Result.metric_value.desc())
        .all()
    )

    # Deduplicate: keep only the first (best) per task
    seen_tasks = set()
    unique_best = []
    for r in best_results:
        if r.task_id not in seen_tasks:
            seen_tasks.add(r.task_id)
            unique_best.append(r)

    return render_template('sota.html', best_results=unique_best)


# ---------------------------------------------------------------------------
# 11. Libraries list
# ---------------------------------------------------------------------------

@main_bp.route('/libraries')
def libraries():
    language = request.args.get('language', '')

    query = Library.query
    if language:
        query = query.filter(Library.language == language)

    query = query.order_by(Library.num_papers.desc())
    all_libraries = query.all()

    languages = db.session.query(Library.language).distinct().order_by(
        Library.language
    ).all()
    languages = [l[0] for l in languages if l[0]]

    return render_template(
        'libraries.html',
        libraries=all_libraries,
        language=language,
        languages=languages,
    )


# ---------------------------------------------------------------------------
# 12. Search
# ---------------------------------------------------------------------------

@main_bp.route('/search')
def search():
    q = request.args.get('q', '').strip()
    if not q:
        return render_template(
            'search_results.html',
            q='',
            papers=[],
            methods=[],
            datasets=[],
            tasks=[],
        )

    papers = Paper.query.filter(
        Paper.title.ilike(f'%{q}%') | Paper.abstract.ilike(f'%{q}%')
    ).order_by(Paper.stars.desc()).limit(20).all()

    methods_found = Method.query.filter(
        Method.name.ilike(f'%{q}%')
    ).order_by(Method.name).limit(20).all()

    datasets_found = Dataset.query.filter(
        Dataset.name.ilike(f'%{q}%')
    ).order_by(Dataset.num_papers.desc()).limit(20).all()

    tasks_found = Task.query.filter(
        Task.name.ilike(f'%{q}%')
    ).order_by(Task.name).limit(20).all()

    return render_template(
        'search_results.html',
        q=q,
        papers=papers,
        methods=methods_found,
        datasets=datasets_found,
        tasks=tasks_found,
    )


# ---------------------------------------------------------------------------
# 13. Star / unstar a paper
# ---------------------------------------------------------------------------

@main_bp.route('/paper/<int:id>/star', methods=['POST'])
def star_paper(id):
    paper = Paper.query.get_or_404(id)
    starred_papers = session.get('starred_papers', [])

    if id in starred_papers:
        # Unstar
        paper.stars = max(0, paper.stars - 1)
        starred_papers.remove(id)
        starred = False
    else:
        # Star
        paper.stars += 1
        starred_papers.append(id)
        starred = True

    session['starred_papers'] = starred_papers
    db.session.commit()
    return jsonify({'stars': paper.stars, 'starred': starred})


# ---------------------------------------------------------------------------
# 14. Add comment
# ---------------------------------------------------------------------------

@main_bp.route('/paper/<int:id>/comment', methods=['POST'])
def add_comment(id):
    paper = Paper.query.get_or_404(id)

    is_json = request.is_json or request.content_type == 'application/json'

    if is_json:
        data = request.get_json(force=True)
        user_name = data.get('user_name', '').strip()
        text = data.get('text', '').strip()
    else:
        user_name = request.form.get('user_name', '').strip()
        text = request.form.get('text', '').strip()

    if not user_name or not text:
        if is_json:
            return jsonify({'error': 'user_name and text are required'}), 400
        abort(400)

    comment = Comment(paper_id=paper.id, user_name=user_name, text=text)
    db.session.add(comment)
    db.session.commit()

    if is_json:
        return jsonify({
            'id': comment.id,
            'user_name': comment.user_name,
            'text': comment.text,
            'created_at': comment.created_at.isoformat(),
        }), 201

    return redirect(url_for('main.paper_detail', arxiv_id=paper.arxiv_id))


# ---------------------------------------------------------------------------
# 15. ENV support routes (JSON only)
# ---------------------------------------------------------------------------

@main_bp.route('/env/reset')
def env_reset():
    """Reset the database to its seed state.

    This drops all rows and re-runs the seeding function.  The actual seed
    function must be importable from the application package.
    """
    try:
        db.drop_all()
        db.create_all()
        # Try to import and run the seed function if it exists
        try:
            from .seed import seed_database
            seed_database()
        except ImportError:
            pass
        return jsonify({'status': 'ok', 'message': 'Database reset to seed state'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@main_bp.route('/env/state')
def env_state():
    """Return current database statistics."""
    return jsonify({
        'status': 'ok',
        'stats': {
            'paper_count': Paper.query.count(),
            'method_count': Method.query.count(),
            'dataset_count': Dataset.query.count(),
            'task_count': Task.query.count(),
            'result_count': Result.query.count(),
            'code_implementation_count': CodeImplementation.query.count(),
            'library_count': Library.query.count(),
            'comment_count': Comment.query.count(),
        },
    })


@main_bp.route('/env/set_user', methods=['POST'])
def env_set_user():
    """Set the session user_name."""
    data = request.get_json(force=True)
    user_name = data.get('user_name', '').strip()
    if not user_name:
        return jsonify({'status': 'error', 'message': 'user_name is required'}), 400
    session['user_name'] = user_name
    return jsonify({'status': 'ok', 'user_name': user_name})
