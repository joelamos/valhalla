// compare_tiles <tile_dir a> <tile_dir b> [changed.csv]
//
// Compares two tile sets byte by byte. The bike network of every edge is read first, then the two
// fields that hold it (DirectedEdge::bike_network_ and EdgeInfo's bike_network_) are set to 0 in
// memory together with the checksum and creation date in the header. So are the bits of complex
// restrictions that Valhalla never sets, see blank_undefined. All other bytes have to match.
// Edges with a different bike network are written to changed.csv.
#include "baldr/complexrestriction.h"
#include "baldr/graphtile.h"
#include "baldr/tilehierarchy.h"

#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <vector>

using namespace valhalla::baldr;
namespace fs = std::filesystem;

std::vector<char> read(const fs::path& p) {
  std::ifstream f(p, std::ios::binary);
  return {std::istreambuf_iterator<char>(f), {}};
}

struct EdgeNet {
  bool flag;
  uint32_t mask;
  uint64_t way;
};

// where the directed edges start. Computed because a tile can have no edges: Valhalla writes tiles
// with only bins where the shape of an edge from another tile passes through (bin_tweeners).
size_t edges_offset(const GraphTileHeader* header) {
  return sizeof(GraphTileHeader) + header->nodecount() * sizeof(NodeInfo) +
         header->transitioncount() * sizeof(NodeTransition);
}

// The constructor of ComplexRestriction doesn't initialize the spare bits and the date and time fields.
// Without a date restriction (has_dt 0) nothing sets or reads them, and the tile gets whatever was in
// memory. Two builds with the same program differ there, so set only those bits to 0.
void blank_undefined(std::vector<char>& bytes) {
  const auto* header = reinterpret_cast<const GraphTileHeader*>(bytes.data());
  size_t at = header->complex_restriction_forward_offset();
  while (at != 0 && at < header->edgeinfo_offset()) {
    const auto* restriction = reinterpret_cast<const ComplexRestriction*>(bytes.data() + at);
    const size_t size = restriction->SizeOf();
    uint64_t words[3];
    std::memcpy(words, bytes.data() + at, sizeof(words));
    words[2] &= (1ull << 47) - 1; // spare_
    if (!restriction->has_dt()) {
      words[0] &= (1ull << 47) - 1;               // begin day, month, week and hours
      words[1] &= (1ull << 46) - 1;               // date type, end day, month, week and hours
      words[2] &= ~(((1ull << 19) - 1) << 21);    // day of week, begin and end minutes
    }
    std::memcpy(bytes.data() + at, words, sizeof(words));
    at += size;
  }
  if (at != header->edgeinfo_offset() && header->complex_restriction_forward_offset() != 0)
    throw std::runtime_error("complex restrictions don't end where the edge infos start");
}

// returns the bike network of each edge and blanks the fields that are allowed to differ
std::vector<EdgeNet> take_networks(const fs::path& dir, const GraphId& id, std::vector<char>& bytes) {
  std::vector<EdgeNet> out;
  auto tile = GraphTile::Create(dir.string(), id);
  const auto* header = tile->header();
  const size_t edges_at = edges_offset(header);
  std::set<size_t> infos;
  for (uint32_t i = 0; i < header->directededgecount(); ++i) {
    const auto* de = tile->directededge(i);
    const auto info = tile->edgeinfo(de);
    out.push_back({de->bike_network(), info.bike_network(), info.wayid()});
    reinterpret_cast<DirectedEdge*>(bytes.data() + edges_at)[i].set_bike_network(false);
    infos.insert(header->edgeinfo_offset() + de->edgeinfo_offset());
  }
  for (const auto at : infos) {
    // second word of EdgeInfoInner: mean_elevation 12 bits, bike_network 4 bits
    uint32_t word;
    std::memcpy(&word, bytes.data() + at + 4, 4);
    word &= ~(0xFu << 12);
    std::memcpy(bytes.data() + at + 4, &word, 4);
  }
  blank_undefined(bytes);
  auto* raw = reinterpret_cast<GraphTileHeader*>(bytes.data());
  raw->set_date_created(0);
  raw->set_raw_checksum(0);
  return out;
}

// Change four things in different tiles, for the self test: the speed of one edge, the bike network flag
// of another edge, the last byte of a tile without edges and the modes of a complex restriction.
int tamper(const fs::path& dir) {
  bool speed = false, flag = false, empty = false, modes = false;
  for (const auto& e : fs::recursive_directory_iterator(dir)) {
    if (e.path().extension() != ".gph")
      continue;
    auto bytes = read(e.path());
    const auto* header = reinterpret_cast<const GraphTileHeader*>(bytes.data());
    auto* edges = reinterpret_cast<DirectedEdge*>(bytes.data() + edges_offset(header));
    const uint32_t count = header->directededgecount();
    if (!empty && count == 0) {
      bytes.back() ^= 1;
      empty = true;
    } else if (!speed && count > 0) {
      edges[count / 2].set_speed(edges[count / 2].speed() + 1);
      speed = true;
    } else if (!modes && header->complex_restriction_forward_offset() < header->edgeinfo_offset()) {
      bytes[header->complex_restriction_forward_offset() + 16] ^= 1 << 4; // lowest bit of modes_
      modes = true;
    } else if (!flag) {
      for (uint32_t i = 0; i < count && !flag; ++i)
        if (edges[i].bike_network()) {
          edges[i].set_bike_network(false);
          flag = true;
        }
      if (!flag)
        continue;
    } else {
      continue;
    }
    std::ofstream(e.path(), std::ios::binary).write(bytes.data(), bytes.size());
  }
  return !(speed && flag && empty && modes);
}

int main(int argc, char** argv) {
  if (std::string(argv[1]) == "--tamper")
    return tamper(argv[2]);
  const fs::path a = argv[1], b = argv[2];
  std::ofstream csv;
  if (argc > 3) {
    csv.open(argv[3]);
    csv << "edge_id,way_id,mask_a,mask_b,flag_a,flag_b\n";
  }
  std::set<fs::path> files_a, files_b;
  for (const auto& [dir, files] : {std::pair{a, &files_a}, std::pair{b, &files_b}})
    for (const auto& e : fs::recursive_directory_iterator(dir))
      if (e.path().extension() == ".gph")
        files->insert(fs::relative(e.path(), dir));
  if (files_a != files_b || files_a.empty()) {
    std::cout << "different tile files\n";
    return 1;
  }
  uint64_t bytes_total = 0, edges = 0, in_network_a = 0, in_network_b = 0, changed = 0, lost = 0;
  uint64_t other_tiles = 0, touched_tiles = 0, flag_vs_mask_a = 0, flag_vs_mask_b = 0, no_edges = 0;
  std::map<std::pair<uint32_t, uint32_t>, uint64_t> transitions;
  for (const auto& f : files_a) {
    auto bytes_a = read(a / f), bytes_b = read(b / f);
    const GraphId id = reinterpret_cast<const GraphTileHeader*>(bytes_a.data())->graphid();
    bytes_total += bytes_a.size();
    no_edges += reinterpret_cast<const GraphTileHeader*>(bytes_a.data())->directededgecount() == 0;
    const auto net_a = take_networks(a, id, bytes_a), net_b = take_networks(b, id, bytes_b);
    if (bytes_a != bytes_b) {
      ++other_tiles;
      std::cout << "other bytes differ in " << f << "\n";
      if (net_a.size() != net_b.size())
        continue;
    }
    bool touched = false;
    for (size_t i = 0; i < net_a.size(); ++i) {
      const auto &x = net_a[i], &y = net_b[i];
      ++edges;
      in_network_a += x.flag;
      in_network_b += y.flag;
      flag_vs_mask_a += (x.flag != (x.mask != 0));
      flag_vs_mask_b += (y.flag != (y.mask != 0));
      if (x.flag != y.flag || x.mask != y.mask) {
        touched = true;
        ++changed;
        ++transitions[{x.mask, y.mask}];
        lost += (x.mask & ~y.mask) != 0 || (x.flag && !y.flag);
        if (csv)
          csv << GraphId(id.tileid(), id.level(), i).value << ',' << y.way << ',' << x.mask << ','
              << y.mask << ',' << x.flag << ',' << y.flag << "\n";
      }
    }
    touched_tiles += touched;
  }
  std::cout << "tiles: " << files_a.size() << " (" << bytes_total << " bytes), " << no_edges << " of them without edges\n"
            << "tiles with any difference outside the bike network fields: " << other_tiles << "\n"
            << "tiles with a changed bike network: " << touched_tiles << "\n"
            << "directed edges: " << edges << "\n"
            << "in a bike network: " << in_network_a << " -> " << in_network_b << "\n"
            << "edges with a changed bike network: " << changed << "\n"
            << "edges that lost a network: " << lost << "\n"
            << "edges where flag and mask disagree: " << flag_vs_mask_a << " -> " << flag_vs_mask_b << "\n";
  for (const auto& [t, n] : transitions)
    std::cout << "  mask " << t.first << " -> " << t.second << ": " << n << "\n";
  return 0;
}
