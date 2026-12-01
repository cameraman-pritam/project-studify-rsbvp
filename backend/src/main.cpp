#include <torch/torch.h>
#include <iostream>
using namespace std;

struct AnswerComparatorImpl : public torch::nn::Module {
    torch::nn::Linear fc1{nullptr}, fc2{nullptr}, fc3{nullptr};

    AnswerComparatorImpl(int64_t input_dim) {
        // Define layers: Input -> 128 -> 64 -> 1 (Similarity Score)
        fc1 = register_module("fc1", torch::nn::Linear(input_dim, 128));
        fc2 = register_module("fc2", torch::nn::Linear(128, 64));
        fc3 = register_module("fc3", torch::nn::Linear(64, 1));
    }

    torch::Tensor forward(torch::Tensor x) {
        x = torch::relu(fc1(x));
        x = torch::relu(fc2(x));
        x = torch::sigmoid(fc3(x)); // Sigmoid constrains output between 0 and 1
        return x;
    }
};
TORCH_MODULE(AnswerComparator);

int main() {
    // Set device to CPU
    torch::Device device(torch::kCPU);
    std::cout << "Running on CPU.\n";

    // Suppose each answer is embedded into a 300-dimensional vector (e.g., Word2Vec/FastText).
    // Concatenating student_vector (300) + base_vector (300) = 600 input features.
    int64_t embedding_dim = 300;
    int64_t input_dim = embedding_dim * 2; 

    // Initialize model
    AnswerComparator model(input_dim);
    model->to(device);

    // Create dummy input: batch size of 1, 600 features
    // In practice, you would populate these with your text embedding vectors.
    torch::Tensor student_embed = torch::randn({1, embedding_dim});
    torch::Tensor base_embed = torch::randn({1, embedding_dim});
    
    // Concatenate student and base embeddings along dimension 1
    torch::Tensor combined_input = torch::cat({student_embed, base_embed}, 1).to(device);

    // Forward pass to get similarity score
    model->eval();
    torch::Tensor score = model->forward(combined_input);

    std::cout << "Predicted Answer Similarity Score: " << score.item<float>() << std::endl;

    return 0;
}