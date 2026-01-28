import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  TextInput,
  Alert,
  RefreshControl,
  Modal,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import api from '../../utils/api';

interface Deal {
  id: string;
  title: string;
  lead_name: string;
  company: string;
  value: number;
  stage: string;
  expected_close_date: string | null;
  notes: string;
  created_at: string;
}

const STAGES = [
  'Prospecting',
  'Qualified',
  'Proposal',
  'Negotiation',
  'Closed Won',
  'Closed Lost',
];

export default function Deals() {
  const [deals, setDeals] = useState<Deal[]>([]);
  const [filteredDeals, setFilteredDeals] = useState<Deal[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [modalVisible, setModalVisible] = useState(false);
  const [editingDeal, setEditingDeal] = useState<Deal | null>(null);
  const [formData, setFormData] = useState({
    title: '',
    lead_name: '',
    company: '',
    value: '',
    stage: 'Prospecting',
    expected_close_date: '',
    notes: '',
  });

  useEffect(() => {
    fetchDeals();
  }, []);

  useEffect(() => {
    if (searchQuery) {
      const filtered = deals.filter(
        (deal) =>
          deal.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
          deal.lead_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          deal.company.toLowerCase().includes(searchQuery.toLowerCase())
      );
      setFilteredDeals(filtered);
    } else {
      setFilteredDeals(deals);
    }
  }, [searchQuery, deals]);

  const fetchDeals = async () => {
    try {
      const response = await api.get('/deals');
      setDeals(response.data);
      setFilteredDeals(response.data);
    } catch (error) {
      Alert.alert('Error', 'Failed to fetch deals');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleSave = async () => {
    if (!formData.title || !formData.lead_name || !formData.company || !formData.value) {
      Alert.alert('Error', 'Please fill in all required fields');
      return;
    }

    try {
      const dealData = {
        ...formData,
        value: parseFloat(formData.value),
      };

      if (editingDeal) {
        await api.put(`/deals/${editingDeal.id}`, dealData);
      } else {
        await api.post('/deals', dealData);
      }
      setModalVisible(false);
      resetForm();
      fetchDeals();
    } catch (error) {
      Alert.alert('Error', 'Failed to save deal');
    }
  };

  const handleDelete = async (id: string) => {
    Alert.alert('Delete Deal', 'Are you sure you want to delete this deal?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Delete',
        style: 'destructive',
        onPress: async () => {
          try {
            await api.delete(`/deals/${id}`);
            fetchDeals();
          } catch (error) {
            Alert.alert('Error', 'Failed to delete deal');
          }
        },
      },
    ]);
  };

  const openModal = (deal?: Deal) => {
    if (deal) {
      setEditingDeal(deal);
      setFormData({
        title: deal.title,
        lead_name: deal.lead_name,
        company: deal.company,
        value: deal.value.toString(),
        stage: deal.stage,
        expected_close_date: deal.expected_close_date || '',
        notes: deal.notes,
      });
    }
    setModalVisible(true);
  };

  const resetForm = () => {
    setEditingDeal(null);
    setFormData({
      title: '',
      lead_name: '',
      company: '',
      value: '',
      stage: 'Prospecting',
      expected_close_date: '',
      notes: '',
    });
  };

  const getStageColor = (stage: string) => {
    const colors: { [key: string]: string } = {
      Prospecting: '#2196F3',
      Qualified: '#FF9800',
      Proposal: '#9C27B0',
      Negotiation: '#FF5722',
      'Closed Won': '#4CAF50',
      'Closed Lost': '#F44336',
    };
    return colors[stage] || '#999';
  };

  const renderDeal = ({ item }: { item: Deal }) => (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <View style={styles.cardTitleRow}>
          <Text style={styles.cardTitle}>{item.title}</Text>
          <Text style={styles.cardValue}>${item.value.toLocaleString()}</Text>
        </View>
        <Text style={styles.cardCompany}>{item.company}</Text>
        <Text style={styles.cardLead}>{item.lead_name}</Text>
      </View>

      <View
        style={[
          styles.stageBadge,
          { backgroundColor: getStageColor(item.stage) },
        ]}
      >
        <Text style={styles.stageText}>{item.stage}</Text>
      </View>

      <View style={styles.cardActions}>
        <TouchableOpacity
          style={styles.actionButton}
          onPress={() => openModal(item)}
        >
          <Ionicons name="create-outline" size={20} color="#007AFF" />
          <Text style={styles.actionText}>Edit</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.actionButton}
          onPress={() => handleDelete(item.id)}
        >
          <Ionicons name="trash-outline" size={20} color="#F44336" />
          <Text style={[styles.actionText, { color: '#F44336' }]}>Delete</Text>
        </TouchableOpacity>
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <View style={styles.searchContainer}>
        <Ionicons name="search" size={20} color="#666" style={styles.searchIcon} />
        <TextInput
          style={styles.searchInput}
          placeholder="Search deals..."
          value={searchQuery}
          onChangeText={setSearchQuery}
        />
      </View>

      <FlatList
        data={filteredDeals}
        renderItem={renderDeal}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.list}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={fetchDeals} />
        }
        ListEmptyComponent={
          <View style={styles.emptyState}>
            <Ionicons name="briefcase-outline" size={64} color="#ccc" />
            <Text style={styles.emptyText}>No deals yet</Text>
            <Text style={styles.emptySubtext}>Tap + to add your first deal</Text>
          </View>
        }
      />

      <TouchableOpacity style={styles.fab} onPress={() => openModal()}>
        <Ionicons name="add" size={28} color="#fff" />
      </TouchableOpacity>

      <Modal
        visible={modalVisible}
        animationType="slide"
        transparent={false}
        onRequestClose={() => {
          setModalVisible(false);
          resetForm();
        }}
      >
        <KeyboardAvoidingView
          behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
          style={styles.modalContainer}
        >
          <View style={styles.modalHeader}>
            <TouchableOpacity
              onPress={() => {
                setModalVisible(false);
                resetForm();
              }}
            >
              <Text style={styles.modalCancel}>Cancel</Text>
            </TouchableOpacity>
            <Text style={styles.modalTitle}>
              {editingDeal ? 'Edit Deal' : 'New Deal'}
            </Text>
            <TouchableOpacity onPress={handleSave}>
              <Text style={styles.modalSave}>Save</Text>
            </TouchableOpacity>
          </View>

          <ScrollView style={styles.modalContent}>
            <Text style={styles.label}>Deal Title *</Text>
            <TextInput
              style={styles.input}
              value={formData.title}
              onChangeText={(text) => setFormData({ ...formData, title: text })}
              placeholder="Q1 Enterprise Deal"
            />

            <Text style={styles.label}>Lead Name *</Text>
            <TextInput
              style={styles.input}
              value={formData.lead_name}
              onChangeText={(text) => setFormData({ ...formData, lead_name: text })}
              placeholder="John Doe"
            />

            <Text style={styles.label}>Company *</Text>
            <TextInput
              style={styles.input}
              value={formData.company}
              onChangeText={(text) => setFormData({ ...formData, company: text })}
              placeholder="Acme Inc."
            />

            <Text style={styles.label}>Deal Value ($) *</Text>
            <TextInput
              style={styles.input}
              value={formData.value}
              onChangeText={(text) => setFormData({ ...formData, value: text })}
              placeholder="50000"
              keyboardType="numeric"
            />

            <Text style={styles.label}>Stage</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false}>
              <View style={styles.stageOptions}>
                {STAGES.map((stage) => (
                  <TouchableOpacity
                    key={stage}
                    style={[
                      styles.stageOption,
                      formData.stage === stage && styles.stageOptionActive,
                      { borderColor: getStageColor(stage) },
                    ]}
                    onPress={() => setFormData({ ...formData, stage })}
                  >
                    <Text
                      style={[
                        styles.stageOptionText,
                        formData.stage === stage &&
                          styles.stageOptionTextActive,
                      ]}
                    >
                      {stage}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </ScrollView>

            <Text style={styles.label}>Expected Close Date</Text>
            <TextInput
              style={styles.input}
              value={formData.expected_close_date}
              onChangeText={(text) =>
                setFormData({ ...formData, expected_close_date: text })
              }
              placeholder="2024-12-31"
            />

            <Text style={styles.label}>Notes</Text>
            <TextInput
              style={[styles.input, styles.textArea]}
              value={formData.notes}
              onChangeText={(text) => setFormData({ ...formData, notes: text })}
              placeholder="Additional notes..."
              multiline
              numberOfLines={4}
            />
          </ScrollView>
        </KeyboardAvoidingView>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  searchContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    margin: 16,
    paddingHorizontal: 16,
    borderRadius: 12,
  },
  searchIcon: {
    marginRight: 8,
  },
  searchInput: {
    flex: 1,
    paddingVertical: 12,
    fontSize: 16,
  },
  list: {
    padding: 16,
    paddingTop: 0,
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
  },
  cardHeader: {
    marginBottom: 12,
  },
  cardTitleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#000',
    flex: 1,
  },
  cardValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#4CAF50',
  },
  cardCompany: {
    fontSize: 14,
    color: '#666',
    marginBottom: 2,
  },
  cardLead: {
    fontSize: 14,
    color: '#999',
  },
  stageBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
    marginBottom: 12,
  },
  stageText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '600',
  },
  cardActions: {
    flexDirection: 'row',
    borderTopWidth: 1,
    borderTopColor: '#f0f0f0',
    paddingTop: 12,
  },
  actionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    marginRight: 24,
  },
  actionText: {
    marginLeft: 4,
    fontSize: 14,
    color: '#007AFF',
  },
  fab: {
    position: 'absolute',
    right: 16,
    bottom: 16,
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#007AFF',
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 4,
  },
  emptyState: {
    alignItems: 'center',
    padding: 48,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#999',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#ccc',
    marginTop: 8,
  },
  modalContainer: {
    flex: 1,
    backgroundColor: '#fff',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  modalTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#000',
  },
  modalCancel: {
    fontSize: 16,
    color: '#666',
  },
  modalSave: {
    fontSize: 16,
    color: '#007AFF',
    fontWeight: '600',
  },
  modalContent: {
    flex: 1,
    padding: 16,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#000',
    marginBottom: 8,
    marginTop: 16,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: '#f9f9f9',
  },
  textArea: {
    height: 100,
    textAlignVertical: 'top',
  },
  stageOptions: {
    flexDirection: 'row',
    paddingBottom: 8,
  },
  stageOption: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    borderWidth: 2,
    marginRight: 8,
  },
  stageOptionActive: {
    backgroundColor: '#007AFF',
    borderColor: '#007AFF',
  },
  stageOptionText: {
    fontSize: 14,
    color: '#666',
  },
  stageOptionTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
});
