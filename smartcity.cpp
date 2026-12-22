#include "smartcity.h"
#include <iostream>
#include <queue>
#include <algorithm>
#include <iomanip>
#include <map>
#include <numeric>
#include <cmath>
#include <string>
#include <fstream>

using namespace std;

const int INF = 1e9;

// ─────────────────────────── DATA STRUCTURES ─────────────────────

struct Edge {         
    int source, destination, weight;
    bool operator<(const Edge& other) const {
        return weight < other.weight;
    }
};

// ─────────────────────────── UNION-FIND ──────────────────────────
struct DSU {
    vector<int> parent, rank;

    DSU(int n) {
        parent.resize(n);
        rank.assign(n, 0);
        iota(parent.begin(), parent.end(), 0);
    }

    int findNode(int x) {
        if (parent[x] == x) return x;
        return parent[x] = findNode(parent[x]);
    }

    bool uniteNodes(int a, int b) {
        int rootA = findNode(a);
        int rootB = findNode(b);

        if (rootA == rootB) return false;

        if (rank[rootA] < rank[rootB]) {
            swap(rootA, rootB);
        }
        parent[rootB] = rootA;
        if (rank[rootA] == rank[rootB]) {
            rank[rootA]++;
        }
        return true;
    }
};



int numNodes = 0;
vector<Intersection> nodes;
vector<Road> roads;
vector<vector<pair<int,int>>> adjacencyList;

void printHeader(const string& title) {
    cout << "\n========== " << title << " ==========\n";
}

void printSuccess(const string& msg) {
    cout << "[OK] " << msg << "\n";
}

void printError(const string& msg) {
    cout << "[ERROR] " << msg << "\n";
}
void buildAdjacencyList() {
    adjacencyList.assign(numNodes, {});

    for (int i = 0; i < roads.size(); i++) {
        if (!roads[i].isClosed) {
            int u = roads[i].source;
            int v = roads[i].destination;

            adjacencyList[u].push_back({v, i});
            adjacencyList[v].push_back({u, i});
        }
    }
}
// ─────────────────────── 1. LOAD SAMPLE CITY ─────────────────────
void loadSampleCity() {
    numNodes = 10;
    nodes.clear();

    nodes = {
        {"62 Police Chowki",        "Government",   40},
        {"Corenthum",   "Commercial",   90},
        {"Devasthali Tower",        "Industrial",   60},
        {"Shipra Sun City ",  "Residential",  30},
        {"Fortis Hospital",  "Medical",      50},
        {"Jaypee University",  "Educational",  70},
        {"Electronic City",     "Transport",    80},
        {"TimeZone",     "Recreational", 55},
        {"Humayums's Tomb",         "Heritage",     20},
        {"Saya",      "Residential",  15}
    };

    roads.clear();
    roads = {
        {0, 1, 4, 500, 65, false, "Vishvash Marg"},
        {0, 3, 6, 300, 30, false, "Sushil Marg"},
        {1, 2, 3, 400, 75, false, "Sector 62 Road"},
        {1, 4, 5, 350, 70, false, "Hathras Highway"},
        {2, 5, 2, 450, 55, false, "Lohia Road"},
        {3, 8, 7, 200, 20, false, "Tulsi Marg "},
        {4, 5, 4, 300, 60, false, "Indrapuram Road "},
        {4, 6, 8, 600, 85, false, "Airport Road"},
        {5, 7, 3, 250, 62, false, "Stadium Street"},
        {6, 7, 5, 500, 75, false, "NH 24"},
        {7, 9, 6, 150, 35, false, "Oshy Marg"},
        {8, 9, 4, 100, 17, false, "East Lane"},
        {2, 6, 9, 400, 70, false, "Industrial Bypass"},
        {0, 4, 7, 300, 45, false, "B bloack Road"}
    };

    buildAdjacencyList();
    printSuccess("Sample city loaded: " + to_string(numNodes) + " intersections, "
       + to_string((int)roads.size()) + " roads.");
}
//_______________________STRING INPUT_______________________________

string getStringInput(const string& prompt) {
    string value;
    cout << prompt;
    if (cin.peek() == '\n') {
        cin.get();
    }
    getline(cin, value);
    return value;
}

char getCharInput(const string& prompt, const string& validChoices) {
    char choice;
    while (true) {
        cout << prompt;
        if (cin >> choice) {
            choice = toupper(choice);
            if (validChoices.find(choice) != string::npos) {
                return choice;
            } else {
                printError("Invalid option. Please choose from [" + validChoices + "].");
            }
        } else {
            printError("Invalid input.");
            cin.clear();
            while (cin.get() != '\n');
        }
    }
}



// ─────────────────────── 2. DISPLAY CITY MAP ─────────────────────
void displayCityMap() {
    printHeader("CITY MAP");

    cout << BOLD << "Intersections (Nodes):\n" << RESET;
    for (int i = 0; i < numNodes; i++) {
        cout << "  [" << i << "] " << MAGENTA << setw(18) << left << nodes[i].name << RESET
             << " Zone: " << setw(14) << left << nodes[i].zone
             << " Traffic: " << nodes[i].trafficLoad << "%\n";
    }
    cout << right;

    cout << "\n" << BOLD << "Roads (Edges):\n" << RESET;
    for (int i = 0; i < (int)roads.size(); i++) {
        const Road& road = roads[i];
        string status = road.isClosed ? (RED + string("CLOSED") + RESET) : (GREEN + string("OPEN  ") + RESET);

        cout << "  [" << setw(2) << i << "] "
             << CYAN << setw(16) << left << nodes[road.source].name << RESET
             << "<-> "
             << CYAN << setw(16) << left << nodes[road.destination].name << RESET
             << " Time:" << setw(2) << road.weight
             << " Capacity:" << setw(4) << road.capacity
             << " Load:" << setw(3) << road.load << "%"
             << " " << status
             << " " << road.name << "\n";
    }
    cout << right;
}

// ─────────────────────── 3. BFS CONNECTIVITY ─────────────────────
bool checkConnectivityBFS(int startNode, vector<bool>& visited) {
    queue<int> q;
    q.push(startNode);
    visited[startNode] = true;

    while (!q.empty()) {
        int u = q.front();
        q.pop();

        for (auto edge : adjacencyList[u]) {
            int v = edge.first;
            if (!visited[v]) {
                visited[v] = true;
                q.push(v);
            }
        }
    }

    for (int i = 0; i < numNodes; i++) {
        if (!visited[i]) return false;
    }
    return true;
}

void reportConnectivity() {
    printHeader("CONNECTIVITY CHECK  (BFS + Union-Find)");
    buildAdjacencyList();

    vector<bool> visited(numNodes, false);
    bool isConnected = checkConnectivityBFS(0, visited);

    if (isConnected) {
        printSuccess("City network is FULLY CONNECTED — all intersections are reachable.");
    } else {
        printWarning("City network has ISOLATED regions:");
        for (int i = 0; i < numNodes; i++) {
            if (!visited[i]) {
                cout << "   " << RED << "Isolated: [" << i << "] " << nodes[i].name << RESET << "\n";
            }
        }
    }

    DSU dsu(numNodes);
    for (const Road& road : roads) {
        if (!road.isClosed) {
            dsu.uniteNodes(road.source, road.destination);
        }
    }

    map<int, vector<int>> components;
    for (int i = 0; i < numNodes; i++) {
        components[dsu.findNode(i)].push_back(i);
    }

    cout << "\n  Total distinct components: " << components.size() << "\n";
    for (auto& pair : components) {
        cout << "  Component: ";
        for (int member : pair.second) {
            cout << nodes[member].name << "  ";
        }
        cout << "\n";
    }
}

// ─────────────────────── 4. BFS SHORTEST HOPS ────────────────────
void shortestPathByHops(int source, int destination) {
    printHeader("SHORTEST PATH BY HOPS  (BFS)");
    buildAdjacencyList();

    vector<int> distance(numNodes, -1);
    vector<int> parent(numNodes, -1);
    queue<int> q;

    distance[source] = 0;
    q.push(source);

    while (!q.empty()) {
        int u = q.front();
        q.pop();

        for (auto edge : adjacencyList[u]) {
            int v = edge.first;
            if (distance[v] == -1) {
                distance[v] = distance[u] + 1;
                parent[v] = u;
                q.push(v);
            }
        }
    }

    if (distance[destination] == -1) {
        printError("No path found (network may be disconnected).");
        return;
    }

    vector<int> path;
    for (int curr = destination; curr != -1; curr = parent[curr]) {
        path.push_back(curr);
    }
    reverse(path.begin(), path.end());

    cout << "  From: " << CYAN << nodes[source].name << RESET
         << "  To: "  << CYAN << nodes[destination].name  << RESET << "\n";
    cout << "  Number of Hops: " << GREEN << distance[destination] << RESET << "\n";
    cout << "  Route: ";

    for (int i = 0; i < (int)path.size(); i++) {
        cout << MAGENTA << nodes[path[i]].name << RESET;
        if (i + 1 < (int)path.size()) cout << " -> ";
    }
    cout << "\n";
}

// ─────────────────────── 5. DIJKSTRA ─────────────────────────────
void runDijkstra(int source, vector<int>& distance, vector<int>& parent) {
    distance.assign(numNodes, INF);
    parent.assign(numNodes, -1);
    distance[source] = 0;

    priority_queue<pair<int,int>, vector<pair<int,int>>, greater<pair<int,int>>> pq;
    pq.push({0, source});

    while (!pq.empty()) {
        int currentDistance = pq.top().first;
        int u = pq.top().second;
        pq.pop();

        if (currentDistance > distance[u]) continue;

        for (auto edge : adjacencyList[u]) {
            int v = edge.first;
            int roadIndex = edge.second;

            int newDistance = distance[u] + roads[roadIndex].weight;
            if (newDistance < distance[v]) {
                distance[v] = newDistance;
                parent[v] = u;
                pq.push({newDistance, v});
            }
        }
    }
}

void shortestWeightedPath(int source, int destination) {
    printHeader("SHORTEST WEIGHTED PATH  (Dijkstra's)");
    buildAdjacencyList();

    vector<int> distance, parent;
    runDijkstra(source, distance, parent);

    if (distance[destination] == INF) {
        printError("No path found.");
        return;
    }

    vector<int> path;
    for (int curr = destination; curr != -1; curr = parent[curr]) {
        path.push_back(curr);
    }
    reverse(path.begin(), path.end());

    cout << "  From: " << CYAN << nodes[source].name << RESET
         << "  To: "  << CYAN << nodes[destination].name  << RESET << "\n";
    cout << "  Total travel time: " << GREEN << distance[destination] << " mins\n" << RESET;
    cout << "  Route: ";

    for (int i = 0; i < (int)path.size(); i++) {
        cout << MAGENTA << nodes[path[i]].name << RESET;
        if (i + 1 < (int)path.size()) cout << " -> ";
    }
    cout << "\n";
}

// ─────────────────────── 6. TARJAN'S ─────────────────────────────
int timerCount;
vector<int> discoveryTime, lowestReachable, parentNode;
vector<bool> visitedNode, isArticulationPoint;
vector<pair<int,int>> criticalBridges;
vector<pair<int,int>> bridges;

void performTarjanDFS(int u, int parentEdgeIndex) {
    visitedNode[u] = true;
    discoveryTime[u] = lowestReachable[u] = timerCount++;
    int childrenCount = 0;

    for (auto edge : adjacencyList[u]) {
        int v = edge.first;
        int roadIndex = edge.second;

        if (roadIndex == parentEdgeIndex) continue;

        if (!visitedNode[v]) {
            childrenCount++;
            parentNode[v] = u;

            performTarjanDFS(v, roadIndex);

            lowestReachable[u] = min(lowestReachable[u], lowestReachable[v]);

            if (parentNode[u] == -1 && childrenCount > 1) {
                isArticulationPoint[u] = true;
            }
            if (parentNode[u] != -1 && lowestReachable[v] >= discoveryTime[u]) {
                isArticulationPoint[u] = true;
            }
            if (lowestReachable[v] > discoveryTime[u]) {
                criticalBridges.push_back({u, v});
                bridges.push_back({u, v});
            }
        } else {
            lowestReachable[u] = min(lowestReachable[u], discoveryTime[v]);
        }
    }
}

void identifyCriticalInfrastructure() {
    printHeader("CRITICAL ROUTES & INTERSECTIONS  (Tarjan's Algorithm)");
    buildAdjacencyList();

    discoveryTime.assign(numNodes, -1);
    lowestReachable.assign(numNodes, -1);
    parentNode.assign(numNodes, -1);
    visitedNode.assign(numNodes, false);
    isArticulationPoint.assign(numNodes, false);
    criticalBridges.clear();
    timerCount = 0;

    for (int i = 0; i < numNodes; i++) {
        if (!visitedNode[i]) {
            performTarjanDFS(i, -1);
        }
    }

    cout << BOLD << "  Critical Roads (Bridges that disconnect parts of city if closed):\n" << RESET;
    if (criticalBridges.empty()) {
        printInfo("No bridges — city has good alternative routes!");
    } else {
        for (auto pair : criticalBridges) {
            int u = pair.first, v = pair.second;
            string roadName = "?";
            for (const Road& r : roads) {
                if ((r.source == u && r.destination == v) || (r.source == v && r.destination == u)) {
                    roadName = r.name;
                    break;
                }
            }
            cout << "  " << RED << "BRIDGE: " << RESET
                 << nodes[u].name << " <-> " << nodes[v].name << "  [" << roadName << "]\n";
        }
    }

    cout << "\n" << BOLD << "  Critical Intersections (Nodes that disconnect city if blocked):\n" << RESET;
    bool anyCriticalIntersection = false;
    for (int i = 0; i < numNodes; i++) {
        if (isArticulationPoint[i]) {
            cout << "  " << RED << "CRITICAL INTERSECTION: " << RESET
                 << "[" << i << "] " << nodes[i].name << " (" << nodes[i].zone << ")\n";
            anyCriticalIntersection = true;
        }
    }
    if (!anyCriticalIntersection) {
        printInfo("No critical intersections — infrastructure is highly robust.");
    }
}

// ─────────────────────── 7. KRUSKAL'S MST ────────────────────────
void calculateMinimumInfrastructureCost() {
    printHeader("MINIMUM INFRASTRUCTURE COST  (Kruskal's MST)");

    vector<Edge> edges;
    for (const Road& r : roads) {
        if (!r.isClosed) {
            edges.push_back({r.source, r.destination, r.weight});
        }
    }
    sort(edges.begin(), edges.end());

    DSU dsu(numNodes);
    int totalCost = 0;
    vector<Edge> mstEdges;

    for (const Edge& edge : edges) {
        if (dsu.uniteNodes(edge.source, edge.destination)) {
            mstEdges.push_back(edge);
            totalCost += edge.weight;
        }
    }

    if ((int)mstEdges.size() < numNodes - 1) {
        printWarning("Graph is disconnected — could only calculate partial Minimum Spanning Tree.");
    }

    cout << BOLD << "  Essential Roads (Cheapest fully connected network):\n" << RESET;
    for (const Edge& e : mstEdges) {
        cout << "  " << GREEN << nodes[e.source].name << " <-> " << nodes[e.destination].name
             << RESET << "  Cost/Time: " << e.weight << "\n";
    }
    cout << "\n  Total minimum cost to keep network connected: " << GREEN << BOLD << totalCost << " units\n" << RESET;
}

// ─────────────────────── 8. FLOYD-WARSHALL ───────────────────────
void calculateAllPairsShortestPaths() {
    printHeader("ALL-PAIRS SHORTEST PATHS  (Floyd-Warshall)");

    vector<vector<int>> distMatrix(numNodes, vector<int>(numNodes, INF));

    for (int i = 0; i < numNodes; i++) {
        distMatrix[i][i] = 0;
    }
    for (const Road& r : roads) {
        if (!r.isClosed) {
            distMatrix[r.source][r.destination] = min(distMatrix[r.source][r.destination], r.weight);
            distMatrix[r.destination][r.source] = min(distMatrix[r.destination][r.source], r.weight);
        }
    }

    for (int k = 0; k < numNodes; k++) {
        for (int i = 0; i < numNodes; i++) {
            for (int j = 0; j < numNodes; j++) {
                if (distMatrix[i][k] < INF && distMatrix[k][j] < INF) {
                    distMatrix[i][j] = min(distMatrix[i][j], distMatrix[i][k] + distMatrix[k][j]);
                }
            }
        }
    }

    cout << "  Distance matrix (Row = Source, Col = Dest):\n\n";
    cout << "       ";
    for (int j = 0; j < numNodes; j++) {
        cout << setw(5) << j;
    }
    cout << "\n  " << string(7 + numNodes * 5, '-') << "\n";

    for (int i = 0; i < numNodes; i++) {
        cout << "  " << setw(3) << i << "  |";
        for (int j = 0; j < numNodes; j++) {
            cout << setw(5) << (distMatrix[i][j] == INF ? -1 : distMatrix[i][j]);
        }
        cout << "\n";
    }

    int diameter = 0, node1 = -1, node2 = -1;
    for (int i = 0; i < numNodes; i++) {
        for (int j = 0; j < numNodes; j++) {
            if (distMatrix[i][j] < INF && distMatrix[i][j] > diameter) {
                diameter = distMatrix[i][j];
                node1 = i;
                node2 = j;
            }
        }
    }

    cout << "\n  City network diameter (Longest shortest trip): " << GREEN << diameter << RESET;
    if (node1 != -1 && node2 != -1) {
        cout << "  (" << nodes[node1].name << " to " << nodes[node2].name << ")\n";
    } else {
        cout << "\n";
    }
    cout << "  (-1 in matrix means destination is unreachable)\n";
}

// ─────────────────────── 9. BELLMAN-FORD ─────────────────────────
void checkSensorAnomalies(int sourceNode) {
    printHeader("SENSOR DATA ANOMALY DETECTION  (Bellman-Ford)");

    vector<int> distance(numNodes, INF);
    distance[sourceNode] = 0;

    for (int iter = 0; iter < numNodes - 1; iter++) {
        for (const Road& r : roads) {
            if (r.isClosed) continue;
            if (distance[r.source] < INF && distance[r.source] + r.weight < distance[r.destination]) {
                distance[r.destination] = distance[r.source] + r.weight;
            }
            if (distance[r.destination] < INF && distance[r.destination] + r.weight < distance[r.source]) {
                distance[r.source] = distance[r.destination] + r.weight;
            }
        }
    }

    bool hasNegativeCycle = false;
    for (const Road& r : roads) {
        if (r.isClosed) continue;
        if (distance[r.source] < INF && distance[r.source] + r.weight < distance[r.destination]) {
            hasNegativeCycle = true; break;
        }
        if (distance[r.destination] < INF && distance[r.destination] + r.weight < distance[r.source]) {
            hasNegativeCycle = true; break;
        }
    }

    cout << "  Source Node: " << nodes[sourceNode].name << "\n\n";
    for (int i = 0; i < numNodes; i++) {
        cout << "  [" << i << "] " << setw(20) << left << nodes[i].name << right;
        if (distance[i] == INF) {
            cout << "  Unreachable\n";
        } else {
            cout << "  " << distance[i] << " units away\n";
        }
    }

    cout << "\n";
    if (hasNegativeCycle) {
        printWarning("Negative travel time detected! There is likely a data corruption.");
    } else {
        printSuccess("No logical errors found in  travel times (Data integrity verified).");
    }
}

// ─────────────────────── 10. CAPACITY PLANNING ───────────────────
void capacityPlanningReport() {
    printHeader("CAPACITY PLANNING  (Road Upgrades Check)");

    cout << "  Current Road Load vs Capacity:\n\n";
    for (const Road& r : roads) {
        if (r.isClosed) continue;

        double utilizationRatio = (double)r.load / r.capacity * 100.0;
        int filledBars = min(20, (int)(utilizationRatio / 5));

        string progress(filledBars, '#');
        progress += string(20 - filledBars, '.');

        string color = utilizationRatio > 80 ? RED : (utilizationRatio > 50 ? YELLOW : GREEN);

        cout << "  " << setw(18) << left << r.name.substr(0, 17) << right
             << " [" << color << progress << RESET << "] "
             << fixed << setprecision(1) << utilizationRatio << "%\n";
    }

    double lowBound = 0.0, highBound = 10.0;

    for (int iterations = 0; iterations < 60; iterations++) {
        double midPoint = (lowBound + highBound) / 2.0;
        bool isSufficient = true;

        for (const Road& r : roads) {
            if (!r.isClosed && r.load > r.capacity * midPoint) {
                isSufficient = false;
                break;
            }
        }

        if (isSufficient) {
            highBound = midPoint;
        } else {
            lowBound = midPoint;
        }
    }

    cout << "\n  Recommended network-wide capacity scaling: "
         << GREEN << BOLD << fixed << setprecision(2) << highBound << "x\n" << RESET;

    if (highBound <= 1.0) {
        printSuccess("Current road capacity is sufficient. No immediate upgrades needed.");
    } else {
        int percentIncrease = (int)ceil((highBound - 1.0) * 100);
        printWarning("Infrastructure overloaded! Advise scaling road capacity by " + to_string(percentIncrease) + "%.");
    }
}
// ─────────────────────── 11. TRAFFIC TREND REPORT ────────────────
void trafficTrendReport() {
    printHeader("TRAFFIC TREND REPORT");

    vector<int> sortedIndices(numNodes);
    iota(sortedIndices.begin(), sortedIndices.end(), 0);

    // Sort indices based on traffic load (descending)
    sort(sortedIndices.begin(), sortedIndices.end(), [](int a, int b){
        return nodes[a].trafficLoad > nodes[b].trafficLoad;
    });

    cout << "  Intersections ranked by traffic congestion:\n\n";
    for (int rank = 0; rank < numNodes; rank++) {
        int i = sortedIndices[rank];
        int load = nodes[i].trafficLoad;

        string color = load > 75 ? RED : (load > 40 ? YELLOW : GREEN);
        string statusText = load > 75 ? "CONGESTED" : (load > 40 ? "MODERATE " : "CLEAR    ");

        int filledBars = load / 5;
        string progress(filledBars, '#');
        progress += string(20 - filledBars, '.');

        cout << "  " << setw(2) << rank + 1 << ". "
             << setw(18) << left << nodes[i].name << right
             << " [" << color << progress << RESET << "] "
             << setw(3) << load << "% " << color << statusText << RESET << "\n";
    }

    int worstRoadIndex = -1, maxRoadLoad = -1;
    for (int i = 0; i < (int)roads.size(); i++) {
        if (!roads[i].isClosed && roads[i].load > maxRoadLoad) {
            maxRoadLoad = roads[i].load;
            worstRoadIndex = i;
        }
    }

    if (worstRoadIndex != -1) {
        cout << "\n  Most congested route: " << RED << roads[worstRoadIndex].name
             << RESET << " (Current Load: " << maxRoadLoad << " vehicles)\n";
    }
}

// ─────────────────────── 18. ADD ROAD ────────────────────────────
void addNewRoad() {
    printHeader("ADD NEW ROAD");

    int source = getIntInput("  From Intersection ID (0-" + to_string(numNodes - 1) + "): ", 0, numNodes - 1);
    int dest = getIntInput("  To Intersection ID   (0-" + to_string(numNodes - 1) + "): ", 0, numNodes - 1);
    int travelTime = getIntInput("  Travel Time (weight): ", 1, 1000);
    int maxCapacity = getIntInput("  Max Capacity (vehicles/hour): ", 1, 10000);
    int currentLoad = getIntInput("  Estimated Current Vehicles (load): ", 0, 10000);
    string roadName = getStringInput("  Road Name: ");

    roads.push_back({source, dest, travelTime, maxCapacity, currentLoad, false, roadName});
    buildAdjacencyList();

    printSuccess("New road added linking '" + nodes[source].name + "' and '" + nodes[dest].name + "'.");
}
//-------------------------------------------------------------------------------------------------------------------

void printWarning(const string& msg) {
    cout << "[WARNING] " << msg << "\n";
}
void printInfo(const string& msg) {
    cout << "[INFO] " << msg << "\n";
}
int getIntInput(const string& prompt, int minVal, int maxVal) {
    int value;
    while (true) {
        cout << prompt;
        if (cin >> value && value >= minVal && value <= maxVal)
            return value;
        cout << "Invalid input\n";
        cin.clear();
        cin.ignore(1000, '\n');
    }
}
//──────────────────────────REMOVE ROAD─────────────────────────
void removeRoadUnderConstruction() {
    printHeader("REMOVE ROAD (UNDER CONSTRUCTION)");

    int source = getIntInput("  Enter Source Node ID: ", 0, numNodes - 1);
    int dest   = getIntInput("  Enter Destination Node ID: ", 0, numNodes - 1);

    bool found = false;

    for (int i = 0; i < roads.size(); i++) {
        if ((roads[i].source == source && roads[i].destination == dest) ||
            (roads[i].source == dest && roads[i].destination == source)) {

            if (roads[i].isClosed) {
                printWarning("Road is already marked as under construction.");
            } else {
                char choice = getCharInput("  Mark as Closed (C) or Open (O)? ", "CO");

                if (choice == 'C') {
                    roads[i].isClosed = true;
                    printWarning("Road marked UNDER CONSTRUCTION.");
                } else {
                    roads[i].isClosed = false;
                    printSuccess("Road is now OPEN.");
                }
                printSuccess("Road between '" + nodes[source].name +
                             "' and '" + nodes[dest].name +
                             "' is now UNDER CONSTRUCTION.");
            }

            found = true;
            break;
        }
    }

    if (!found) {
        printError("No such road exists between given nodes.");
    }

    buildAdjacencyList();  
}


//-------------------------------------------GRAPH----------------------------
void exportGraphToFile() {
    ofstream file("graph.txt");

    file << numNodes << "\n";

    for (int i = 0; i < numNodes; i++) {
        file << nodes[i].name << "\n";
    }

    for (auto &r : roads) {
        if (!r.isClosed) {
            file << r.source << " "
                 << r.destination << " "
                 << r.weight << " "
                 << r.load << "\n";
        }
    }
    file << "BRIDGES\n";
    for(auto &b : bridges){
      file << b.first << " " << b.second << "\n";
    }

    file.close();
    cout << "[OK] Graph exported with names\n";
}
//---------------------------------------------------------------------------------