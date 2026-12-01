#include <crow.h>
#include <torch/torch.h>
#include <sstream>

int main() {
    crow::SimpleApp app;

    CROW_ROUTE(app, "/")([]() {
        torch::Tensor tensor = torch::rand({2, 3});
        
        std::ostringstream oss;
        oss << "xyz backend (CrowCpp + LibTorch) running on Debian!\n\nTensor:\n" << tensor << "\n";
        return oss.str();
    });

    app.port(18080).multithreaded().run();
    return 0;
}
