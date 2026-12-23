# Bicycle routes before and after

Each map shows one bicycle trip that Valhalla routes differently once it reads route relations with several values, such as `route=bicycle;foot` + `network=rcn;rwn`. The thin orange line is the route before, the thick blue line is the route after, and the green band is the trail that now counts as a bike network.

These 12 trips are hand-picked from the ones that changed, because the difference is easy to see. Most trips stay the same:

| Random trips near the changed trails | Trips tried | Took another path | Of these, longer | Of these, slower |
| --- | ---: | ---: | ---: | ---: |
| [Utah](../mac/results/utah/utah-routes.txt) | 3,000 | 46 | 21 | 39 |
| [Bonneville Shoreline Trail](../mac/results/utah/utah-10657432-routes.txt), Utah | 3,000 | 40 | 15 | 31 |
| [New Hampshire](../mac/results/new-hampshire/new-hampshire-routes.txt) | 3,000 | 110 | 73 | 82 |
| [Concord - Lake Sunapee Rail Trail](../mac/results/new-hampshire/new-hampshire-7300836-routes.txt), New Hampshire | 3,000 | 1 | 0 | 1 |
| [Germany](../mac/results/germany/germany-routes.txt) | 3,000 | 189 | 173 | 162 |

Valhalla looks for the lowest cost, not the shortest time. Bicycle costing makes roads and paths in a bike network slightly cheaper, so a new route can be longer or slower. The cost went down on every trip that took another path. The legends show length, time and cost.

"This trip on the trail" counts only the parts of the trail whose bike network changed. The `/locate` counts are for the whole trail. They use bicycle costing, so ways that are closed to bicycles are missing from them.

## Utah

### [Bonneville Shoreline Trail, Centerville](https://www.openstreetmap.org/relation/10657432)

Between Centerville and Farmington, Utah  
`route=bicycle;foot`, `network=rcn;rwn`  
This trip on the trail: 0.7 km before, 3.5 km after

The old route follows streets most of the way, and the new one joins the trail partway.

After a tile rebuild, `/locate` reports the regional cycling network on 546 of the Bonneville Shoreline Trail's 561 ways, up from 6.

This map is older than the others. Its legend says "Upstream" for before and "With the patch" for after.

<img src="../results/trails/bonneville-route.png" width="640" alt="Map of two bicycle routes from Centerville to the hills near Farmington. The old one follows streets, the new one follows the trail.">

### [Bonneville Shoreline Trail, Ogden](https://www.openstreetmap.org/relation/10657432)

In the hills between Ogden and North Ogden, Utah  
`route=bicycle;foot`, `network=rcn;rwn`  
This trip on the trail: 1.1 km before, 6.5 km after

The old route leaves the trail for Mountain Road, and the new one stays on the trail the whole way.

After a tile rebuild, `/locate` reports the regional cycling network on 546 of the Bonneville Shoreline Trail's 561 ways, up from 6.

<img src="bonneville-ogden.png" width="640" alt="Map of two bicycle routes near Ogden. The old one leaves the trail for a road, the new one stays on the trail.">

### [Bonneville Shoreline Trail, Bountiful](https://www.openstreetmap.org/relation/10657432)

In the mountains above Bountiful, Utah  
`route=bicycle;foot`, `network=rcn;rwn`  
This trip on the trail: 0 km before, 6.9 km after

Both routes use mountain paths, but the old one follows the Mahogany Ridge and Grandview Peak trails and the new one the Bonneville Shoreline Trail.

After a tile rebuild, `/locate` reports the regional cycling network on 546 of the Bonneville Shoreline Trail's 561 ways, up from 6.

<img src="bonneville-bountiful.png" width="640" alt="Map of two bicycle routes in the mountains above Bountiful. The new one follows the Bonneville Shoreline Trail, the old one other paths.">

### [Cinch Trail](https://www.openstreetmap.org/relation/11277112)

North Fork Park, Weber County, Utah  
`route=foot;mtb`, `network=lwn`  
This trip on the trail: 0 km before, 1.7 km after

The old route follows North Fork Road and North Fork Park Road, and the new one takes the Cinch Trail.

After a tile rebuild, `/locate` reports the mountain biking network on 2 of the Cinch Trail's 2 ways, up from 0.

<img src="cinch-trail.png" width="640" alt="Map of two bicycle routes in North Fork Park. The old one follows roads, the new one takes the Cinch Trail.">

## New Hampshire

### [Jolly Rand Trail](https://www.openstreetmap.org/relation/17155052)

Exeter, New Hampshire  
`route=bicycle;hiking`, `network=lcn`  
This trip on the trail: 0.6 km before, 1.8 km after

The old route leaves the trail for Heritage Way and Kingston Road, and the new one stays on it as far as White Oak Drive.

After a tile rebuild, `/locate` reports the local cycling network on 21 of the Jolly Rand Trail's 21 ways, up from 0.

<img src="jolly-rand-trail.png" width="640" alt="Map of two bicycle routes in Exeter. The old one leaves the trail for streets, the new one stays on the trail.">

### [Concord - Lake Sunapee Rail Trail](https://www.openstreetmap.org/relation/7300836)

Concord, New Hampshire  
`route=foot;bicycle`, `network=rcn;rwn`  
This trip on the trail: 0.1 km before, 0.7 km after

The old route stays on Bog Road, and the new one moves over to the rail trail beside it.

After a tile rebuild, `/locate` reports the regional cycling network on 21 of the Concord - Lake Sunapee Rail Trail's 21 ways, up from 0.

<img src="concord-lake-sunapee-rail-trail.png" width="640" alt="Map of two bicycle routes in Concord. The old one stays on Bog Road, the new one moves to the rail trail beside it.">

### [Broken Boulder Trail](https://www.openstreetmap.org/relation/11687988)

Bear Brook State Park, New Hampshire  
`route=hiking;mtb`, `network=lwn;lcn`  
This trip on the trail: 0 km before, 3.3 km after

The old route goes around to the east on small roads and other paths, and the new one takes the Broken Boulder Trail.

After a tile rebuild, `/locate` reports the mountain biking network on 6 of the Broken Boulder Trail's 6 ways, up from 0.

<img src="broken-boulder-trail.png" width="640" alt="Map of two bicycle routes in Bear Brook State Park. The new one takes the Broken Boulder Trail, the old one goes around to the east.">

### [Hall Mountain Marsh Trail](https://www.openstreetmap.org/relation/11687989)

Bear Brook State Park, New Hampshire  
Hall Mountain Marsh Trail: `route=hiking;mtb`, `network=lwn`  
This trip on the trail: 0 km before, 2.2 km after  
[Ferret Trail](https://www.openstreetmap.org/relation/13124907): `route=hiking;mtb`, `network=lwn;lcn`  
This trip on the trail: 0 km before, 0.4 km after

The old route follows the Hall Mountain Trail on tracks, and the new one takes the Hall Mountain Marsh Trail and a short part of the Ferret Trail.

After a tile rebuild, `/locate` reports the mountain biking network on 3 of the Hall Mountain Marsh Trail's 3 ways and 4 of the Ferret Trail's 4 ways, both up from 0.

<img src="hall-mountain-marsh-trail.png" width="640" alt="Map of two bicycle routes in Bear Brook State Park. The old one follows a track to the south, the new one the Hall Mountain Marsh Trail.">

## Germany

### [Ochsenweg, Exkurs Ochsenschleichweg](https://www.openstreetmap.org/relation/1661796)

Near Grauel, Schleswig-Holstein  
`route=bicycle`, `network=lcn;lwn`  
This trip on the trail: 0.3 km before, 2.5 km after

The old route goes through Grauel, mostly on paths beside the main roads, and the new one follows this detour of the Ochsenweg on farm tracks and small roads.

After a tile rebuild, `/locate` reports the local cycling network on 82 of this Ochsenweg detour's 82 ways, up from 29.

<img src="ochsenweg.png" width="640" alt="Map of two bicycle routes near Grauel. The old one follows main roads, the new one follows the Ochsenweg on farm tracks.">

### [Riederinger Rundn](https://www.openstreetmap.org/relation/4217868)

Near Riedering, Bavaria  
`route=bicycle;hiking`, `network=lcn;lwn`  
This trip on the trail: 1.4 km before, 3.5 km after

Both ends of the trip are on the trail, and the new route follows it the whole way instead of leaving it for a track and the main road.

After a tile rebuild, `/locate` reports the local cycling network on 183 of the Riederinger Rundn's 184 ways, up from 70. The other way is a track closed to bicycles.

<img src="riederinger-rundn.png" width="640" alt="Map of two bicycle routes near Riedering. The new one follows the trail from start to end, the old one leaves it in the middle.">

### [Naturpalette](https://www.openstreetmap.org/relation/8859310)

Near Breitbrunn am Chiemsee, Bavaria  
`route=bicycle;hiking`, `network=lcn`  
This trip on the trail: 0 km before, 1.3 km after

The old route goes north on and beside the main roads, and the new one takes the small road through Unterkitzing, which is part of the trail.

After a tile rebuild, `/locate` reports the local cycling network on 176 of the Naturpalette's 176 ways, up from 109.

<img src="naturpalette.png" width="640" alt="Map of two bicycle routes near Breitbrunn am Chiemsee. The old one goes north beside main roads, the new one cuts across on the trail.">

### [750 Jahre Dallgow-Döberitz](https://www.openstreetmap.org/relation/14361206)

Dallgow-Döberitz, Brandenburg, just west of Berlin  
`route=bicycle;hiking`, `network=lcn`  
This trip on the trail: 0.7 km before, 1.4 km after

Both routes use part of the trail, but the new one turns onto Bahnhofstraße, where it follows the trail for longer, and crosses the B 5 farther east.

After a tile rebuild, `/locate` reports the local cycling network on 123 of the trail's 133 ways, up from 7. The other 10 are footways and steps that bicycles can't use.

<img src="dallgow-doeberitz.png" width="640" alt="Map of two bicycle routes in Dallgow-Döberitz. The old one goes south on Wilmsstraße, the new one follows the trail on Bahnhofstraße.">

## How the maps and counts were made

The routes come from the saved results of the [Mac rerun](../mac/), so nothing was routed again. For a relation with `mtb` in `route`, Valhalla uses its mountain bike network with any `network` value, even `lwn`.

The `/locate` counts compare tiles from before the fix (`907fb2291`) with tiles from after it. For the Bonneville Shoreline Trail, the Concord - Lake Sunapee Rail Trail and the Ochsenweg detour they come from the Mac rerun, which used the full extracts and revision `e6436e9`. The other eight trails were checked with [networks.sh](../trails/networks.sh) on small sections around them, for example `bash trails/networks.sh germany 14361206`, with [per-way results here](../results/networks). Those ran with the binaries of the earlier revision `16c480d`, which gave the same bike networks as `e6436e9` on every edge of all three extracts. [locate.csv](locate.csv) compares every count with the [changed ways](../mac/results) in the full tiles. They agree on every way that `/locate` found.

[maps.json](maps.json) lists the trips, and [trail-km.csv](trail-km.csv) has the kilometers on each trail. To draw the maps again, put the Geofabrik extracts of 2026-12-21 (`utah-261221.osm.pbf`, `new-hampshire-261221.osm.pbf`, `germany-261221.osm.pbf`) in one folder and run this from the top of this branch:

```sh
pip install osmium==4.4.0 matplotlib numpy shapely
python3 gallery/sections.py gallery/maps.json path/to/extracts sections   # cuts out the surroundings
python3 gallery/draw.py gallery/maps.json sections gallery
python3 gallery/trail_km.py gallery/maps.json sections > gallery/trail-km.csv
python3 gallery/check_locate.py gallery/maps.json path/to/extracts > gallery/locate.csv
```

## License of the data

The maps and tables contain data from OpenStreetMap, © OpenStreetMap contributors, available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
