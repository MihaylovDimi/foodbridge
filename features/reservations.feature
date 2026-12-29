Feature: Reserve and cancel donations
  As a charity
  I want to reserve an available donation and cancel it if plans change
  So that the donor knows we are coming and no food is wasted

  Background:
    Given these listings exist:
      | category | postcode | status    | hours |
      | Bakery   | CB1 2AB  | Available | 24    |
      | Dairy    | CB4 1XY  | Available | 24    |
    And I am logged in as a charity

  Scenario: US-05 AC1 and AC2 Reserve an available donation
    When I reserve the listing at "CB1 2AB"
    Then the listing at "CB1 2AB" is reserved by me
    And I see the listing at "CB1 2AB"
    When I open the available donations page
    Then I see 1 listings
    And I do not see the listing at "CB1 2AB"

  Scenario: US-06 AC1 A donation reserved by another charity is refused
    Given another charity has reserved the listing at "CB1 2AB"
    When I reserve the listing at "CB1 2AB"
    Then I see the error "This donation is no longer available."
    And the listing at "CB1 2AB" is not reserved by me

  Scenario: US-07 AC1 Cancel a reservation
    Given I have reserved the listing at "CB1 2AB"
    When I cancel my reservation of the listing at "CB1 2AB"
    Then the listing at "CB1 2AB" is available again
    When I open the available donations page
    Then I see 2 listings    