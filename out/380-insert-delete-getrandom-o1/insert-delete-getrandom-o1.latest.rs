use std::collections::HashMap;
use std::collections::hash_map::Entry;
use rand::RngExt;
struct RandomizedSet {
    set_map: HashMap<i32,usize>,
    set_vec: Vec<i32>,
}
impl RandomizedSet {
    fn new() -> Self {
        Self{
            set_map: HashMap::new(),
            set_vec: vec![]
        }
    }
    fn insert(&mut self, val: i32) -> bool {
        match self.set_map.entry(val) {
            Entry::Occupied(_) => false,
            Entry::Vacant(e) => { e.insert(self.set_vec.len()); self.set_vec.push(val); true }
        }
    }
    fn remove(&mut self, val: i32) -> bool {
        let Some(idx) = self.set_map.remove(&val) else { return false; };
        if self.set_vec.len() -1 != idx {
            self.set_map.insert(self.set_vec[self.set_vec.len()-1],idx);
            self.set_vec.swap_remove(idx);
        }
        else{
            self.set_vec.pop();
        }
        true
    }
    fn get_random(&self) -> i32 {
        self.set_vec[rand::rng().random_range(0..self.set_vec.len())]
    }
}