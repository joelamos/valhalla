// Preloaded into valhalla_build_tiles: std::random_device always gives the same number. Valhalla uses it
// to shuffle the order in which it processes tiles, and some results depend on that order (see README).
// With one thread and a fixed order, builds of the same data can be compared byte by byte.
#include <cstdio>
#include <random>
unsigned int std::random_device::_M_getval() {
  std::fputs("fixed seed\n", stderr);
  return 42;
}
