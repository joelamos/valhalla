#include "baldr/graphconstants.h"
#include "gurka.h"

#include <gtest/gtest.h>

using namespace valhalla;

namespace {

// route and network of a relation
struct RouteTags {
  std::string route;
  std::string network;
};

struct BikeNetworkCase {
  RouteTags list;
  // the relations that would describe the same routes without lists
  std::vector<RouteTags> separate;
  uint32_t expected;
};

gurka::relation make_relation(const std::string& way, const RouteTags& tags) {
  gurka::relation relation{{{gurka::way_member, way, ""}},
                           {{"type", "route"}, {"route", tags.route}}};
  if (!tags.network.empty()) {
    relation.tags["network"] = tags.network;
  }
  return relation;
}

class BikeNetwork : public ::testing::TestWithParam<BikeNetworkCase> {};

} // namespace

// AB is in the relation with the lists, BC is in the separate relations
TEST_P(BikeNetwork, ListMatchesSeparateRelations) {
  const auto layout = gurka::detail::map_to_coordinates("A----B----C", 100);
  const gurka::ways ways = {{"AB", {{"highway", "residential"}}},
                            {"BC", {{"highway", "residential"}}}};

  gurka::relations relations = {make_relation("AB", GetParam().list)};
  for (const auto& tags : GetParam().separate) {
    relations.push_back(make_relation("BC", tags));
  }

  auto map = gurka::buildtiles(layout, ways, {}, relations, "test/data/gurka_bike_network");
  baldr::GraphReader reader(map.config.get_child("mjolnir"));

  for (const auto& [begin, end] : {std::pair{"A", "B"}, std::pair{"B", "C"}}) {
    const auto [edge_id, edge] = gurka::findEdgeByNodes(reader, layout, begin, end);
    EXPECT_EQ(reader.edgeinfo(edge_id).bike_network(), GetParam().expected) << begin << end;
    EXPECT_EQ(edge->bike_network(), GetParam().expected != 0) << begin << end;
  }
}

INSTANTIATE_TEST_SUITE_P(
    SingleValues,
    BikeNetwork,
    ::testing::Values(BikeNetworkCase{{"bicycle", "rcn"}, {{"bicycle", "rcn"}}, baldr::kRcn},
                      BikeNetworkCase{{"bicycle", "mtb"}, {{"bicycle", "mtb"}}, baldr::kMcn},
                      BikeNetworkCase{{"mtb", "rcn"}, {{"mtb", "rcn"}}, baldr::kMcn},
                      BikeNetworkCase{{"foot", "rcn"}, {{"foot", "rcn"}}, 0}));

INSTANTIATE_TEST_SUITE_P(
    Lists,
    BikeNetwork,
    ::testing::Values(
        // the order of the lists has no meaning
        BikeNetworkCase{{"bicycle;foot", "rcn;rwn"},
                        {{"bicycle", "rcn"}, {"foot", "rwn"}},
                        baldr::kRcn},
        BikeNetworkCase{{"foot;bicycle", "rcn;rwn"},
                        {{"bicycle", "rcn"}, {"foot", "rwn"}},
                        baldr::kRcn},
        // only one of the tags is a list
        BikeNetworkCase{{"bicycle", "rcn;rwn"}, {{"bicycle", "rcn"}}, baldr::kRcn},
        BikeNetworkCase{{"bicycle;foot", "ncn"}, {{"bicycle", "ncn"}, {"foot", ""}}, baldr::kNcn},
        // more than one cycling network
        BikeNetworkCase{{"bicycle", "lcn;rcn"},
                        {{"bicycle", "lcn"}, {"bicycle", "rcn"}},
                        baldr::kLcn | baldr::kRcn},
        // mtb doesn't hide the cycling network
        BikeNetworkCase{{"bicycle;mtb", "rcn"},
                        {{"bicycle", "rcn"}, {"mtb", "rcn"}},
                        baldr::kRcn | baldr::kMcn},
        BikeNetworkCase{{"bicycle", "rcn;mtb"},
                        {{"bicycle", "rcn"}, {"bicycle", "mtb"}},
                        baldr::kRcn | baldr::kMcn},
        BikeNetworkCase{{"mtb;hiking", "rcn;rwn"}, {{"mtb", "rcn"}, {"hiking", "rwn"}}, baldr::kMcn},
        // no cycling network in the list
        BikeNetworkCase{{"bicycle;foot", "rwn"}, {{"bicycle", "rwn"}, {"foot", "rwn"}}, 0},
        BikeNetworkCase{{"mtb;hiking", "rwn"}, {{"mtb", "rwn"}, {"hiking", "rwn"}}, baldr::kMcn},
        BikeNetworkCase{{"mtb;hiking", ""}, {{"mtb", ""}, {"hiking", ""}}, 0},
        // spaces, empty, repeated and unknown parts
        BikeNetworkCase{{" foot ; bicycle;;bicycle;", ";rwn; rcn ;rcn;xyz"},
                        {{"bicycle", "rcn"}, {"foot", "rwn"}},
                        baldr::kRcn},
        // parts only match as a whole
        BikeNetworkCase{{"bicycle_road;foot", "rcn;rwn"}, {{"foot", "rwn"}}, 0},
        BikeNetworkCase{{"bicycle;foot", "rcn:old;rwn"}, {{"foot", "rwn"}}, 0}));
