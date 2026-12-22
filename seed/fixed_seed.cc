// Preloaded into the unmodified valhalla_build_tiles to remove what is random in it, so that builds of the
// same data with one thread can be compared byte by byte (see README):
// 1. std::random_device, which Valhalla uses to shuffle the order in which it processes tiles
// 2. the getrandom system call, which LuaJIT uses to seed the order of keys in its tables
// 3. the order in which Valhalla reads the tags from a Lua table. With a constant seed that order still
//    depends on every string in graph.lua, which the patch changes. Here it is always alphabetical.
#include <algorithm>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <random>
#include <string>
#include <sys/syscall.h>
#include <vector>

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

// weak, because the library is also loaded into programs without Lua
struct lua_State;
#pragma weak lua_gettop
#pragma weak lua_settop
#pragma weak lua_type
#pragma weak lua_pushnil
#pragma weak lua_pushvalue
#pragma weak lua_pushlstring
#pragma weak lua_tolstring
#pragma weak lua_rawget
extern "C" {
int lua_gettop(lua_State*);
void lua_settop(lua_State*, int);
int lua_type(lua_State*, int);
void lua_pushnil(lua_State*);
void lua_pushvalue(lua_State*, int);
void lua_pushlstring(lua_State*, const char*, size_t);
const char* lua_tolstring(lua_State*, int, size_t*);
void lua_rawget(lua_State*, int);

// same contract as the original: pops a key, pushes the next key and its value, or nothing at the end
int lua_next(lua_State* L, int index) {
  static const auto real = reinterpret_cast<int (*)(lua_State*, int)>(dlsym(RTLD_NEXT, "lua_next"));
  static thread_local std::vector<std::string> keys;
  static thread_local size_t next;
  const int table = index < 0 ? lua_gettop(L) + 1 + index : index;
  if (lua_type(L, -1) == 0) { // nil: a new traversal
    static const bool once = std::fputs("fixed seed: tag order\n", stderr);
    (void)once;
    keys.clear();
    next = 0;
    lua_pushnil(L);
    while (real(L, table)) {
      size_t length;
      if (lua_type(L, -2) != 4) { // only string keys are expected
        std::fputs("fixed seed: a key is not a string\n", stderr);
        std::abort();
      }
      const char* key = lua_tolstring(L, -2, &length);
      keys.emplace_back(key, length);
      lua_settop(L, -2);
    }
    std::sort(keys.begin(), keys.end());
  }
  lua_settop(L, -2);
  if (next == keys.size())
    return 0;
  lua_pushlstring(L, keys[next].data(), keys[next].size());
  ++next;
  lua_pushvalue(L, -1);
  lua_rawget(L, table);
  return 1;
}
}
