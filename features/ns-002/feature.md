# Empezar con la implementacion del modelo


Bien, actualmente el codigo de las funciones estan harcodeadas.

Lo que necesitamos es que ahora esa logica este dentro de un agente y 
que tanto la creacion de la query como la validacion de esta misma sean herramientas que llame al agente

El flujo de cada herramienta es la siguiente:

herramienta de creacion de query:

Arma un system prompt que contiene las instrucciones y la estructura de las tablas, despues se le manda al modelo ese system prompt con el mensaje del usuario.

herramienta de validacion de query:

Esta herramienta se dispara despues de la primera herramienta y valida el formato de la query, los campos y los nombres de las tablas,
en caso de que la query esta bien armada se devuelve is_validated en true, en caso contrario, esta herramienta tendra que recrear la query con un system prompt que 
contiene las instrucciones y la estructura de las tablas, se le manda al modelo el system pomprt con la query mal armada, y despues se devuelve is_validated en falso con 
fix_sql_query que es la query arreglada por esta tool

Por ultimo, el modelo recibe la query y hace la pegada, despues de eso los resultados de esa query son mandados a un modelo de inferenicia para que devuelva la respuesta al usuario

el modelo a usar para esto es sonnet 4.6

la api key sera subministrada por la varaible de entorno hablada en la documentacion del proyecto.

Se recomienda encarecidamente utilizar la skill de prompt-builder para la creacion del prompt
