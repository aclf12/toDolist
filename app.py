from datetime import *
from flask import *
from sqlalchemy import *
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']= 'sqlite:///list.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy()
db.init_app(app)

app.secret_key = 'TO_DO_LIST'

class toDoListEisenhower(db.Model):
    __tablename__ = 'toDoList'

    id = db.Column(db.Integer, primary_key = True) # Identificador
    title_task = db.Column(db.String, nullable = False) # Nome da Task
    description_task = db.Column(db.String) # Detalhamento da Task
    complexity = db.Column(db.Integer)
    urgency = db.Column(db.Integer)
    category_priority = db.Column(db.String)
    status = db.Column(db.String)
    data_criacao = db.Column(db.DateTime, default = datetime.now())

LIMIAR = 6

@app.route('/')
def index():
    
    #FAZER AGORA
    fill_doNow = select(toDoListEisenhower).filter(toDoListEisenhower.category_priority == 'FAZER AGORA')
    doNow = db.session.scalars(fill_doNow).all()
    #AGENDAR
    fill_agend = toDoListEisenhower.query.filter_by(category_priority = 'AGENDAR')
    agend_ = db.session.scalars(fill_agend).all()
    
    #DELEGAR
    fill_passOther = toDoListEisenhower.query.filter_by(category_priority = 'DELEGAR')
    passOther = db.session.scalars(fill_passOther).all()

    #ELIMINAR
    fill_del = toDoListEisenhower.query.filter_by(category_priority = 'ELIMINAR')
    delete = db.session.scalars(fill_del).all()

    return render_template('index.html', listDo_now = doNow, 
                           listDo_agnd = agend_, listDo_passOther = passOther,
                            listDo_del = delete)

#create
@app.route('/create_task', methods = ['POST'])
def create_task():
    titulo = request.form['task_title']
    descricao = request.form['task_description']
    complexidade = int(request.form['complexity'])
    urgencia = int(request.form['urgency'])
    categoria_prioridade = None
    situacao = None

    if complexidade >= LIMIAR and urgencia >= LIMIAR:
        categoria_prioridade = 'FAZER AGORA'
        situacao = 'PENDENTE'
    elif complexidade >= LIMIAR and urgencia < LIMIAR:
        categoria_prioridade = 'AGENDAR'
        situacao = 'PENDENTE'
    elif complexidade < LIMIAR and urgencia >= LIMIAR:
        categoria_prioridade = 'DELEGAR'
        situacao = 'PENDENTE'
    else:
        categoria_prioridade = 'ELIMINAR'
        situacao = 'PENDENTE'

    new_task = toDoListEisenhower(title_task = titulo, description_task = descricao,
                                  complexity = complexidade, urgency = urgencia,
                                  category_priority = categoria_prioridade, status = situacao)
    db.session.add(new_task)
    db.session.commit()

    return redirect('/')

#update
@app.route('/update/<int:id>', methods = ['POST'])
def update_tasks(id):
    task = db.session.get(toDoListEisenhower, id)

    if task:
        if task.status == 'PENDENTE':
            task.status = 'CONCLUIDO'
            db.session.commit()
        else:
            task.status = 'PENDENTE'
            db.session.commit()

    return redirect('/')

#delete
@app.route('/delete/<int:id>', methods = ['POST'])
def delete_tasks(id):
    task= toDoListEisenhower.query.get(id)

    db.session.delete(task)
    db.session.commit()
    return redirect('/')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5153)
