public class LotService {
    public List<Lot> tous() {
        return lotRepository.findAll();
    }

    public Page<Lot> page(int n) {
        return lotRepository.findAll(PageRequest.of(n, 50));
    }
}
