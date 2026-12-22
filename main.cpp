#include <iostream>
#include "smartcity.h"
using namespace std;

// ─────────────────────── MENU ────────────────────────────────────
void displayMenu() {
    cout << "\n" << BOLD << CYAN;
    cout << "====================================================\n";
    cout << "        SMART CITY INFRASTRUCTURE ANALYSER\n";
    cout << "====================================================\n" << RESET << BOLD;

    cout << " [1]  Display City Map\n";
    cout << " [2]  Check Network Connectivity (BFS)\n";
    cout << " [3]  Shortest Path by Hops (BFS)\n";
    cout << " [4]  Shortest Weighted Path (Dijkstra)\n";
    cout << " [5]  Critical Roads & Intersections (Tarjan)\n";
    cout << " [6]  Minimum Infrastructure Cost (MST)\n";
    cout << " [7]  All-Pairs Shortest Paths\n";
    cout << " [8]  Closet Availability\n";
    cout << " [9]  Capacity Planning\n";
    cout << " [10] Traffic Trend Report\n";
    cout << " [11] Add Road\n";
    cout << " [12] Remove Road\n";
    cout << " [13] Export Graph for Visualization\n";
    cout << " [0]  Exit\n";

    cout << CYAN << "====================================================\n" << RESET;
}

// ─────────────────────────── MAIN ────────────────────────────────
int main() {
     system("chcp 65001 > nul");

     cout << BOLD << GREEN
     << "\n====================================================\n"
     << "   Smart City Infrastructure Analyser\n"
     << "   JIIT, Sector 62, Noida  -  CP Lab\n"
     << "====================================================\n"
     << RESET;

    loadSampleCity();

    while (true) {
        displayMenu();

        int choice = getIntInput("  Enter your choice (0-13): ", 0, 13);

        if (choice == 0) {
            cout << GREEN << BOLD << "\n  Shutting down. Goodbye!\n" << RESET;
            break;
        }

        switch (choice) {
            case 1:  displayCityMap(); break;
    case 2:  reportConnectivity(); break;

    case 3: {
        int source = getIntInput("  Source Node ID: ", 0, numNodes - 1);
        int dest   = getIntInput("  Dest Node ID: ", 0, numNodes - 1);
        shortestPathByHops(source, dest);
        break;
    }

    case 4: {
        int source = getIntInput("  Source Node ID: ", 0, numNodes - 1);
        int dest   = getIntInput("  Dest Node ID: ", 0, numNodes - 1);
        shortestWeightedPath(source, dest);
        break;
    }

    case 5:  identifyCriticalInfrastructure(); break;
    case 6:  calculateMinimumInfrastructureCost(); break;
    case 7:  calculateAllPairsShortestPaths(); break;

    case 8: {
        int source = getIntInput("  Source Node ID: ", 0, numNodes - 1);
        checkSensorAnomalies(source);
        break;
    }

    case 9:  capacityPlanningReport(); break;
    case 10: trafficTrendReport(); break;
    case 11: addNewRoad() ;break;
    case 12: removeRoadUnderConstruction(); break;
    case 13: exportGraphToFile(); break;

    default: cout << "Invalid choice\n";
}

        cout << "\n  Press Enter to continue...";
        string pause;
        getline(cin, pause); 
        if (cin.peek() == '\n') cin.get();
    }

    return 0;
}
