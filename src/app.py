"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, Vehicle, Favorite
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

current_user_id = 1

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    users = [user.serialize() for user in users]

    return jsonify(users), 200


@app.route('/users/<int:user_id>', methods=['GET'])
def get_user_id(user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({"error": "Usuario no encontrado"}), 404
    
    return jsonify(user.serialize()), 200


@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    favorites = Favorite.query.filter_by(user_id=current_user_id).all()
    favorites = [favorite.serialize() for favorite in favorites]

    return jsonify(favorites), 200


@app.route('/people', methods=['GET'])
def get_people():
    people = People.query.all()
    people = [person.serialize() for person in people]

    return jsonify(people), 200


@app.route('/people/<int:people_id>', methods=['GET'])
def get_people_id(people_id):
    person = People.query.get(people_id)
    if person is None:
        return jsonify({"error": "Persona no encontrada"}), 404
    
    return jsonify(person.serialize()), 200


@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    person = People.query.get(people_id)
    if person is None:
        return jsonify({"error": "Persona no encontrada"}), 404
    
    excisting= Favorite.query.filter_by(user_id=current_user_id, people_id=people_id).first()
    if excisting:
        return jsonify({"error": "La persona ya está en favoritos"}), 400
    
    favorite = Favorite(user_id=current_user_id, people_id=people_id)
    db.session.add(favorite)
    db.session.commit()

    return jsonify(favorite.serialize()), 201



@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    favorite = Favorite.query.filter_by(user_id=current_user_id, people_id=people_id).first()
    if favorite is None:
        return jsonify({"error": "La persona no está en favoritos"}), 404
    
    db.session.delete(favorite)
    db.session.commit()

    return jsonify({"message": "Favorito eliminado"}), 200


@app.route('/planets', methods=['GET'])
def get_planets():
    planets = Planet.query.all()
    planets = [planet.serialize() for planet in planets]

    return jsonify(planets), 200


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet_id(planet_id):
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({"error": "Planeta no encontrado"}), 404
    
    return jsonify(planet.serialize()), 200


@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({"error": "Planeta no encontrado"}), 404
    
    excisting= Favorite.query.filter_by(user_id=current_user_id, planet_id=planet_id).first()
    if excisting:
        return jsonify({"error": "El planeta ya está en favoritos"}), 400
    
    favorite = Favorite(user_id=current_user_id, planet_id=planet_id)
    db.session.add(favorite)
    db.session.commit()

    return jsonify(favorite.serialize()), 201


@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    favorite = Favorite.query.filter_by(user_id=current_user_id, planet_id=planet_id).first()
    if favorite is None:
        return jsonify({"error": "El planeta no está en favoritos"}), 404
    
    db.session.delete(favorite)
    db.session.commit()

    return jsonify({"message": "Favorito eliminado"}), 200


@app.route('/vehicles', methods=['GET'])
def get_vehicles():
    vehicles = Vehicle.query.all()
    vehicles = [vehicle.serialize() for vehicle in vehicles]

    return jsonify(vehicles), 200


@app.route('/vehicles/<int:vehicle_id>', methods=['GET'])
def get_vehicle_id(vehicle_id):
    vehicle = Vehicle.query.get(vehicle_id)
    if vehicle is None:
        return jsonify({"error": "Vehículo no encontrado"}), 404
    
    return jsonify(vehicle.serialize()), 200


@app.route('/favorite/vehicle/<int:vehicle_id>', methods=['POST'])
def add_favorite_vehicle(vehicle_id):
    vehicle = Vehicle.query.get(vehicle_id)
    if vehicle is None:
        return jsonify({"error": "Vehículo no encontrado"}), 404
    
    excisting= Favorite.query.filter_by(user_id=current_user_id, vehicle_id=vehicle_id).first()
    if excisting:
        return jsonify({"error": "El vehículo ya está en favoritos"}), 400
    
    favorite = Favorite(user_id=current_user_id, vehicle_id=vehicle_id)
    db.session.add(favorite)
    db.session.commit()

    return jsonify(favorite.serialize()), 201



@app.route('/favorite/vehicle/<int:vehicle_id>', methods=['DELETE'])
def delete_favorite_vehicle(vehicle_id):
    favorite = Favorite.query.filter_by(user_id=current_user_id, vehicle_id=vehicle_id).first()
    if favorite is None:
        return jsonify({"error": "El vehículo no está en favoritos"}), 404
    
    db.session.delete(favorite)
    db.session.commit()

    return jsonify({"message": "Favorito eliminado"}), 200







# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
