# Navidad Mod (Forge 1.20.1)

Mod de Navidad con árbol personalizable, regalos "blind box" y decoraciones.

## Contenido
- **Árbol de Navidad**: multibloque de 3x3 de base y 4 de alto (se coloca con un solo item).
  Cada parte del árbol admite adornos: click derecho con un adorno lo cuelga justo donde apuntas.
  Agachado + mano vacía quita el adorno más cercano. Romper el árbol suelta todo.
- **Estrella de Navidad**: item aparte; click derecho en el árbol la pone en la punta.
- **Adornos**: 8 bolas de colores, bastón de caramelo, campanita, copo, galleta, acebo, personajes originales
  (gatito, cápsula, murciélago, monstruito, robotito) y 3 adornos personalizados.
- **Regalos blind box** (6 colores): se abren con click derecho (la tapa salta, sale un premio sorpresa).
  *No tienen receta*: los reparte el staff (creativo / `/give`).
- **Decoraciones**: muñeco de nieve, Santa, reno, cascanueces, corona, guirnalda, calcetín, luces, globo de nieve,
  vela, peluches/figuras y 3 marcos personalizados.

## Staff: qué sale de los regalos
1. **Por color (global)**: datapack que sobreescriba `data/navidadmod/loot_tables/gifts/<color>.json`
   (`red, green, blue, gold, purple, pink`). Es una loot table normal de tipo `minecraft:chest`.
2. **Regalo individual**: agachado + mano vacía + click derecho (permiso nivel 2) abre un cofre de 27 slots.
   Lo que pongas ahí es el premio; al abrirse sale **un** objeto al azar de los puestos.
   Si rompes el regalo con *pico/mano* conserva el contenido al recogerlo.
3. `GiveAll:1b` en el NBT del block entity entrega todo el contenido en vez de uno.
   Ej: `/data merge block ~ ~ ~ {GiveAll:1b}`

## Compilar
`./gradlew build` → `build/libs/navidadmod-<version>.jar`. GitHub Actions lo compila y lo publica en Releases.
Los assets se regeneran con `python3 tools/gen_assets.py` (requiere Pillow).

## Árboles
3 tamaños (3x3x4, 5x5x7, 7x7x10) en 6 acabados: verde, nevado, blanco, rosa, celeste y negro.
Las celdas vacías de las esquinas altas no se generan. Los adornos brillan y el árbol emite luz.

## Decoración grande y trineo volador
- Inflables (muñeco de nieve, Santa, pingüino, reno, árbol), faroles de 3 bloques (negro, verde, caramelo; emiten luz) y bastones gigantes (rojo, verde, azul).
- Reno grande + trineo grande + Santa grande: ponlos en fila (reno delante del trineo, misma dirección) y la cuerda del reno entra al trineo.
- **Trineo Volador de Santa (Staff)**: item sin receta (`/give @s navidadmod:santa_sleigh`). Click derecho en el suelo lo invoca (permiso nivel 2). Click derecho sobre él para subir; W acelera hacia donde miras (mirar arriba/abajo sube/baja), S frena, shift para bajar. Golpearlo (staff) lo recoge.

## Comida y gorros
- Pan de Pascua (+ rebanadas), Cola de Mono (bebida: regeneración y velocidad, devuelve la botella) y Galletas de Jengibre.
- Gorro de Santa, Gorro de Elfo y Cuernos de Reno: se equipan en la cabeza (click derecho) y se ven en 3D.
