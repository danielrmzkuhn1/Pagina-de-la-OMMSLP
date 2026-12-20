INSERT IGNORE INTO edicion (anio) VALUES (YEAR(CURDATE()));
SET @edicion = (SELECT id_edicion FROM edicion WHERE anio = YEAR(CURDATE()));

INSERT IGNORE INTO etapa (id_edicion, nombre, estado) VALUES (@edicion, 'Prueba', 'activa');
SET @etapa = (SELECT id_etapa FROM etapa WHERE id_edicion = @edicion AND nombre = 'Prueba');

INSERT INTO examen (id_etapa, titulo, estado)
SELECT @etapa, 'Examen prueba', 'publicado' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM examen WHERE id_etapa = @etapa AND titulo = 'Examen prueba');
SET @examen = (SELECT id_examen FROM examen WHERE id_etapa = @etapa AND titulo = 'Examen prueba');

-- Disponible para todos los grados
INSERT IGNORE INTO examen_categoria (id_examen, id_categoria)
SELECT @examen, id_categoria FROM categoria;

INSERT IGNORE INTO problema (id_examen, orden, contenido_editor, respuesta_correcta, puntaje) VALUES
(@examen, 1, JSON_OBJECT('enunciado', '¿Cuánto es 2 + 2?'), '4', 1),
(@examen, 2, JSON_OBJECT('enunciado', '¿Cuánto es 5 * 3?'), '15', 1),
(@examen, 3, JSON_OBJECT('enunciado', '¿Cuánto es 10 / 2?'), '5', 1),
(@examen, 4, JSON_OBJECT('enunciado', '¿Cuánto es 7 - 4?'), '3', 1);

