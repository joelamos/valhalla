// Preloaded into valhalla_build_tiles to make two sources of random numbers constant, so that builds of
// the same data with one thread can be compared byte by byte (see README):
// 1. std::random_device, which Valhalla uses to shuffle the order in which it processes tiles
// 2. the getrandom system call, which LuaJIT uses to seed the order of keys in its tables
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
#include <random>
#include <sys/syscall.h>

unsigned int std::random_device::_M_getval() {
  std::fputs("fixed seed: tile order\n", stderr);
  return 42;
}

extern "C" long syscall(long number, ...) noexcept {
  long a[6];
  va_list args;
  va_start(args, number);
  for (auto& x : a)
    x = va_arg(args, long);
  va_end(args);
  if (number == SYS_getrandom) {
    std::fputs("fixed seed: getrandom\n", stderr);
    std::memset(reinterpret_cast<void*>(a[0]), 42, a[1]);
    return a[1];
  }
  static const auto real = reinterpret_cast<long (*)(long, ...)>(dlsym(RTLD_NEXT, "syscall"));
  return real(number, a[0], a[1], a[2], a[3], a[4], a[5]);
}
