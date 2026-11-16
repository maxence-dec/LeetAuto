use std::collections::HashMap;
use rand::RngExt;

struct RandomizedSet {
    set_map: HashMap<i32,usize>,
    set_vec: Vec<i32>,
}

/** 
 * `&self` means the method takes an immutable reference.
 * If you need a mutable reference, change it to `&mut self` instead.
 */
impl RandomizedSet {

    fn new() -> Self {
        Self{
            set_map: HashMap::new(),
            set_vec: vec![]
        }
    }
    
    fn insert(&mut self, val: i32) -> bool {
        if self.set_map.contains_key(&val) { return false; }
        self.set_map.insert(val, self.set_vec.len());
        self.set_vec.push(val);
        true
    }
    
    fn remove(&mut self, val: i32) -> bool {
        if !self.set_map.contains_key(&val) { return false; }

        if self.set_vec.len() -1 != self.set_map[&val] {
            let result = self.set_map.remove(&val);
            self.set_map.insert(self.set_vec[self.set_vec.len()-1],result.unwrap());
            self.set_vec.swap_remove(result.unwrap());
        }
        else{
            self.set_vec.pop();
            self.set_map.remove(&val);
        }
        return true
    }
    
    fn get_random(&self) -> i32 {
        return self.set_vec[rand::rng().random_range(0..self.set_vec.len())]
    }
}

/**
 * Your RandomizedSet object will be instantiated and called as such:
 * let obj = RandomizedSet::new();
 * let ret_1: bool = obj.insert(val);
 * let ret_2: bool = obj.remove(val);
 * let ret_3: i32 = obj.get_random();
 */