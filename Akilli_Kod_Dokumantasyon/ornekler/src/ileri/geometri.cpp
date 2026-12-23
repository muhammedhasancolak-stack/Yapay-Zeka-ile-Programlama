#include <cmath>
#include <iostream>
#include <stdexcept>

class Daire {
public:
    explicit Daire(double yaricap) : yaricap_(yaricap) {
        if (yaricap <= 0) {
            throw std::invalid_argument("Yaricap pozitif olmali");
        }
    }

    double alan() const { return std::acos(-1.0) * yaricap_ * yaricap_; }

    double cevre() const { return 2 * std::acos(-1.0) * yaricap_; }

private:
    double yaricap_;
};

double mesafe(double x1, double y1, double x2, double y2) {
    return std::hypot(x2 - x1, y2 - y1);
}

int main() {
    Daire daire(2);
    std::cout << daire.alan() << " " << daire.cevre() << " " << mesafe(0, 0, 3, 4) << "\n";
}
