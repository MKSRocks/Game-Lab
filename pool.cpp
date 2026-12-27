#include <array>
#include <cassert>
#include <cstdint>
#include <optional>

// Fixed storage for short-lived particle state. Do not retain pointers after release.
struct Particle { float x, y; };
struct Handle { unsigned slot; std::uint64_t generation; };

template<unsigned N> class Pool {
    struct Entry {
        std::optional<Particle> value;
        std::uint64_t generation = 0;
        unsigned next = N;
    };
    std::array<Entry,N> entries{};
    unsigned head = 0;
public:
    Pool(){ for(unsigned i=0;i<N;i++) entries[i].next=i+1; }
    std::optional<Handle> spawn(Particle value){
        if(head==N) return {};
        unsigned index=head;
        auto& e=entries[index];
        head=e.next;
        e.value=value;
        return Handle{index,++e.generation};
    }
    Particle* get(Handle h){
        if(h.slot>=N) return nullptr;
        auto& e=entries[h.slot];
        return e.value && e.generation==h.generation ? &*e.value : nullptr;
    }
    bool release(Handle h){
        if(!get(h)) return false;
        auto& e=entries[h.slot];
        e.value.reset();
        e.next=head;
        head=h.slot;
        return true;
    }
};

int main(){
    Pool<2> pool;
    auto a=pool.spawn({1,2}).value();
    auto b=pool.spawn({3,4}).value();
    assert(!pool.spawn({0,0}));
    assert(pool.release(a));
    assert(!pool.release(a));
    for(int i=0;i<100000;i++){
        auto c=pool.spawn({5,6}).value();
        assert(!pool.get(a) && pool.get(c)->y==6);
        assert(pool.release(c));
    }
    assert(pool.get(b)->x==3);
    assert(!pool.get({2,0}));
}
