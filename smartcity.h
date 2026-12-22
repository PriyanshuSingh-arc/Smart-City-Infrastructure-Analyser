#ifndef SMARTCITY_H
#define SMARTCITY_H


#define RESET   "\033[0m"
#define BOLD    "\033[1m"
#define RED     "\033[31m"
#define GREEN   "\033[32m"
#define YELLOW  "\033[33m"
#define CYAN    "\033[36m"
#define MAGENTA "\033[35m"
#define BLUE    "\033[34m"

#include <vector>
#include <string>
using namespace std;

struct Intersection {
    string name;
    string zone;
    int trafficLoad;
};

struct Road {
    int source, destination;
    int weight;
    int capacity;
    int load;
    bool isClosed;
    string name;
};

extern int numNodes;
extern vector<Intersection> nodes;
extern vector<Road> roads;
extern vector<vector<pair<int,int>>> adjacencyList;

void loadSampleCity();
void displayCityMap();
bool checkConnectivityBFS(int startNode, vector<bool>& visited);
void reportConnectivity();
void shortestPathByHops(int source, int destination);
void runDijkstra(int source, vector<int>& distance, vector<int>& parent);
void shortestWeightedPath(int source, int destination);
void performTarjanDFS(int u, int parentEdgeIndex);
void displayMenu();
void identifyCriticalInfrastructure();
void calculateMinimumInfrastructureCost();
void calculateAllPairsShortestPaths();
void checkSensorAnomalies(int sourceNode);
void capacityPlanningReport();
void trafficTrendReport();
void addNewRoad();
void printInfo(const string& msg);
void printWarning(const string& msg);
char getCharInput(const string& prompt, const string& validChoices);
string getStringInput(const string& prompt);
void exportGraphToFile();
void removeRoadUnderConstruction();
int getIntInput(const string& prompt, int minVal, int maxVal);


#endif